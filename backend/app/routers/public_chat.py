import json
import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from ..chat_hub import hub
from ..chat_status import close_stale_conversations
from ..chat_tree import resolve_turn, topic_label
from ..database import get_db, one, rows

router = APIRouter(prefix="/public/chat", tags=["public-chat"])


class SessionBody(BaseModel):
    visitor_token: str | None = None
    locale: str = "en"
    page_url: str = ""
    topic: str = ""


class PublicMessageBody(BaseModel):
    visitor_token: str
    body: str
    topic: str = ""
    locale: str = "en"
    page_url: str = ""


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _guest_name(token: str) -> str:
    tail = (token or "guest")[-4:].upper()
    return f"Guest {tail}"


def _parse_message(row: dict) -> dict:
    item = dict(row)
    raw = item.pop("meta", "") or ""
    meta = {}
    if raw:
        try:
            meta = json.loads(raw)
        except json.JSONDecodeError:
            meta = {}
    item["tips"] = meta.get("tips") or []
    item["cta"] = meta.get("cta")
    item["node"] = meta.get("node") or ""
    return item


def _messages(conn, conversation_id: int):
    found = rows(
        conn,
        "SELECT id, sender, body, created_at, meta FROM chat_messages WHERE conversation_id = ? ORDER BY id",
        (conversation_id,),
    )
    return [_parse_message(item) for item in found]


def _operator_joined(conn, conversation_id: int) -> bool:
    found = one(
        conn,
        "SELECT id FROM chat_messages WHERE conversation_id = ? AND sender = 'operator' LIMIT 1",
        (conversation_id,),
    )
    return bool(found)


def _ensure_conversation(conn, token: str, locale: str, page_url: str, topic: str):
    ts = _now()
    token = (token or "").strip() or f"guest-{secrets.token_hex(8)}"
    conv = one(conn, "SELECT * FROM chat_conversations WHERE visitor_token = ?", (token,))
    label = topic_label(topic)
    if not conv:
        cur = conn.execute(
            """INSERT INTO chat_conversations
               (visitor_token, visitor_name, visitor_email, topic, page_url, locale, last_seen, status, chat_phase, tree_node, created_at, updated_at)
               VALUES (?, ?, '', ?, ?, ?, ?, 'open', 'bot', '', ?, ?)""",
            (token, _guest_name(token), label, page_url or "/", locale or "en", ts, ts, ts),
        )
        conv = one(conn, "SELECT * FROM chat_conversations WHERE id = ?", (cur.lastrowid,))
        return token, conv
    conn.execute(
        """UPDATE chat_conversations
           SET last_seen = ?,
               page_url = COALESCE(NULLIF(?, ''), page_url),
               locale = COALESCE(NULLIF(?, ''), locale),
               topic = COALESCE(NULLIF(?, ''), topic)
           WHERE id = ?""",
        (ts, page_url, locale, label, conv["id"]),
    )
    conv = one(conn, "SELECT * FROM chat_conversations WHERE id = ?", (conv["id"],))
    return token, conv


def _insert_message(conn, conversation_id: int, sender: str, body: str, ts: str, meta: dict | None = None):
    cur = conn.execute(
        "INSERT INTO chat_messages (conversation_id, sender, body, created_at, meta) VALUES (?, ?, ?, ?, ?)",
        (conversation_id, sender, body, ts, json.dumps(meta or {}, ensure_ascii=False)),
    )
    row = one(conn, "SELECT id, sender, body, created_at, meta FROM chat_messages WHERE id = ?", (cur.lastrowid,))
    return _parse_message(row)


@router.post("/session")
def open_session(body: SessionBody):
    with get_db() as conn:
        close_stale_conversations(conn)
        token, conv = _ensure_conversation(conn, body.visitor_token or "", body.locale, body.page_url, body.topic)
        messages = _messages(conn, conv["id"])
    return {"visitor_token": token, "conversation": conv, "messages": messages}


@router.get("/thread")
def get_thread(visitor_token: str):
    with get_db() as conn:
        close_stale_conversations(conn)
        conv = one(conn, "SELECT * FROM chat_conversations WHERE visitor_token = ?", (visitor_token.strip(),))
        if not conv:
            raise HTTPException(status_code=404, detail="Chat session not found")
        conn.execute("UPDATE chat_conversations SET last_seen = ? WHERE id = ?", (_now(), conv["id"]))
        messages = _messages(conn, conv["id"])
        conv = one(conn, "SELECT * FROM chat_conversations WHERE id = ?", (conv["id"],))
    return {"conversation": conv, "messages": messages}


@router.post("/messages")
def send_public_message(body: PublicMessageBody):
    text = body.body.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    ts = _now()
    with get_db() as conn:
        close_stale_conversations(conn)
        token, conv = _ensure_conversation(conn, body.visitor_token, body.locale, body.page_url, body.topic)
        visitor = _insert_message(conn, conv["id"], "visitor", text, ts)
        phase = "live" if _operator_joined(conn, conv["id"]) or conv.get("chat_phase") == "live" else (conv.get("chat_phase") or "bot")
        bots = []
        turn = resolve_turn(text, body.topic, phase)
        next_phase = phase
        node = conv.get("tree_node") or ""
        if turn:
            next_phase = turn.phase
            node = turn.node or node
            for index, reply in enumerate(turn.replies):
                is_last = index == len(turn.replies) - 1
                meta = {
                    "tips": turn.tips if is_last and next_phase == "bot" else [],
                    "cta": turn.cta if is_last else None,
                    "node": turn.node,
                }
                bots.append(_insert_message(conn, conv["id"], "bot", reply, ts, meta))
        # Any new message reopens a closed room
        conn.execute(
            """UPDATE chat_conversations
               SET updated_at = ?, last_seen = ?, chat_phase = ?, tree_node = ?,
                   status = CASE WHEN status = 'closed' THEN 'open' ELSE status END
               WHERE id = ?""",
            (ts, ts, next_phase, node, conv["id"]),
        )
        messages = _messages(conn, conv["id"])
        conv = one(conn, "SELECT * FROM chat_conversations WHERE id = ?", (conv["id"],))
    hub.notify(
        {
            "type": "message",
            "conversation_id": conv["id"],
            "visitor_token": token,
            "sender": "visitor",
            "preview": text,
        },
        visitor_token=token,
    )
    return {"visitor_token": token, "conversation": conv, "visitor": visitor, "bots": bots, "messages": messages}


@router.websocket("/ws")
async def public_ws(websocket: WebSocket, visitor_token: str):
    token = (visitor_token or "").strip()
    if not token:
        await websocket.close(code=1008)
        return
    await websocket.accept()
    hub.add_visitor(token, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        hub.drop(websocket, token)
    except Exception:
        hub.drop(websocket, token)

import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from ..chat_hub import hub
from ..chat_status import close_stale_conversations
from ..database import get_db, one, rows
from ..security import current_user, decode_token

router = APIRouter(prefix="/chat", tags=["chat"])


class MessageBody(BaseModel):
    body: str


class StatusBody(BaseModel):
    status: str


class ReadBody(BaseModel):
    last_message_id: int | None = None


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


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
    return item


@router.get("/conversations")
def list_conversations(status: str | None = None, _: dict = Depends(current_user)):
    sql = """
        SELECT c.id, c.visitor_token, c.visitor_name, c.visitor_email, c.topic, c.page_url, c.locale,
               c.last_seen, c.status, c.chat_phase, c.created_at, c.updated_at,
               (SELECT body FROM chat_messages WHERE conversation_id = c.id ORDER BY id DESC LIMIT 1) AS last_message,
               (SELECT sender FROM chat_messages WHERE conversation_id = c.id ORDER BY id DESC LIMIT 1) AS last_sender,
               (SELECT id FROM chat_messages WHERE conversation_id = c.id ORDER BY id DESC LIMIT 1) AS last_message_id,
               (SELECT COUNT(*) FROM chat_messages WHERE conversation_id = c.id) AS messages_count,
               (SELECT COUNT(*) FROM chat_messages m
                 WHERE m.conversation_id = c.id
                   AND m.sender = 'visitor'
                   AND m.id > COALESCE(c.admin_last_read_id, 0)) AS unread_count
        FROM chat_conversations c
        WHERE EXISTS (SELECT 1 FROM chat_messages m WHERE m.conversation_id = c.id)
    """
    params: list = []
    if status:
        sql += " AND c.status = ?"
        params.append(status)
    sql += " ORDER BY datetime(c.updated_at) DESC"
    with get_db() as conn:
        close_stale_conversations(conn)
        items = rows(conn, sql, tuple(params))
        open_count = one(
            conn,
            """SELECT COUNT(*) AS c FROM chat_conversations c
               WHERE c.status = 'open'
                 AND EXISTS (SELECT 1 FROM chat_messages m WHERE m.conversation_id = c.id)""",
        )["c"]
        unread_total = one(
            conn,
            """SELECT COALESCE(SUM(unread), 0) AS c FROM (
                 SELECT (SELECT COUNT(*) FROM chat_messages m
                          WHERE m.conversation_id = c.id
                            AND m.sender = 'visitor'
                            AND m.id > COALESCE(c.admin_last_read_id, 0)) AS unread
                 FROM chat_conversations c
                 WHERE EXISTS (SELECT 1 FROM chat_messages m WHERE m.conversation_id = c.id)
               )""",
        )["c"]
    return {"items": items, "open": open_count, "waiting": unread_total, "unread": unread_total}


@router.get("/conversations/{cid}")
def get_conversation(cid: int, _: dict = Depends(current_user)):
    with get_db() as conn:
        close_stale_conversations(conn)
        conv = one(
            conn,
            """SELECT id, visitor_token, visitor_name, visitor_email, topic, page_url, locale,
                      last_seen, status, chat_phase, tree_node, created_at, updated_at
               FROM chat_conversations WHERE id = ?""",
            (cid,),
        )
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        messages = rows(
            conn,
            """SELECT id, sender, body, created_at, meta FROM chat_messages
               WHERE conversation_id = ? ORDER BY id""",
            (cid,),
        )
    conv["messages"] = [_parse_message(item) for item in messages]
    return conv


@router.post("/conversations/{cid}/messages")
def send_message(cid: int, body: MessageBody, user: dict = Depends(current_user)):
    text = body.body.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    ts = _now()
    with get_db() as conn:
        conv = one(conn, "SELECT id, visitor_token FROM chat_conversations WHERE id = ?", (cid,))
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        cur = conn.execute(
            "INSERT INTO chat_messages (conversation_id, sender, body, created_at, meta) VALUES (?, 'operator', ?, ?, '')",
            (cid, text, ts),
        )
        conn.execute(
            """UPDATE chat_conversations
               SET updated_at = ?, chat_phase = 'live', admin_last_read_id = ?,
                   status = CASE WHEN status = 'closed' THEN 'open' ELSE status END
               WHERE id = ?""",
            (ts, cur.lastrowid, cid),
        )
        row = one(conn, "SELECT id, sender, body, created_at, meta FROM chat_messages WHERE id = ?", (cur.lastrowid,))
    msg = _parse_message(row)
    hub.notify(
        {
            "type": "message",
            "conversation_id": cid,
            "visitor_token": conv["visitor_token"],
            "sender": "operator",
            "preview": text,
        },
        visitor_token=conv["visitor_token"],
    )
    return msg


@router.patch("/conversations/{cid}")
def patch_conversation(cid: int, body: StatusBody, _: dict = Depends(current_user)):
    if body.status not in ("open", "pending", "closed"):
        raise HTTPException(status_code=400, detail="Invalid status")
    with get_db() as conn:
        conv = one(conn, "SELECT id FROM chat_conversations WHERE id = ?", (cid,))
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        conn.execute(
            "UPDATE chat_conversations SET status = ?, updated_at = ? WHERE id = ?",
            (body.status, _now(), cid),
        )
    return {"ok": True, "status": body.status}


@router.post("/conversations/{cid}/read")
def mark_read(cid: int, body: ReadBody = ReadBody(), _: dict = Depends(current_user)):
    with get_db() as conn:
        conv = one(conn, "SELECT id, admin_last_read_id FROM chat_conversations WHERE id = ?", (cid,))
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        last = body.last_message_id or (
            one(conn, "SELECT MAX(id) AS id FROM chat_messages WHERE conversation_id = ?", (cid,)) or {}
        ).get("id") or 0
        current = conv.get("admin_last_read_id") or 0
        if last > current:
            conn.execute("UPDATE chat_conversations SET admin_last_read_id = ? WHERE id = ?", (last, cid))
            current = last
    return {"ok": True, "admin_last_read_id": current}


@router.websocket("/ws")
async def admin_ws(websocket: WebSocket, token: str = Query(default="")):
    try:
        decode_token(token)
    except HTTPException:
        await websocket.close(code=1008)
        return
    await websocket.accept()
    hub.add_admin(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        hub.drop(websocket)
    except Exception:
        hub.drop(websocket)

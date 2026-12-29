import json
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends

from ..chat_status import close_stale_conversations
from ..database import get_db, one, rows
from ..security import current_user
from .forms import strip_file_content

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

FORM_LABELS = {
    "hire": "Hiring Requests",
    "apply": "Applications",
    "partner": "Partner Inquiries",
    "book_call": "Booked Calls",
    "contact": "Contact Messages",
    "dispatch": "Dispatch Requests",
    "home_service": "Home Service",
    "newsletter": "Newsletter",
}


def _day_key(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d")


@router.get("")
def dashboard(_: dict = Depends(current_user)):
    now = datetime.now(timezone.utc)
    week_ago = (now - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago_iso = week_ago.isoformat()
    prev_week_start = (week_ago - timedelta(days=7)).isoformat()

    with get_db() as conn:
        close_stale_conversations(conn)
        pages = one(conn, "SELECT COUNT(*) AS c FROM pages WHERE group_key != 'global'")["c"]
        fields = one(conn, "SELECT COUNT(*) AS c FROM content_fields")["c"]
        forms_new = one(conn, "SELECT COUNT(*) AS c FROM form_submissions WHERE status = 'new'")["c"]
        forms_total = one(conn, "SELECT COUNT(*) AS c FROM form_submissions")["c"]
        chats_open = one(
            conn,
            """SELECT COUNT(*) AS c FROM chat_conversations c
               WHERE c.status = 'open'
                 AND EXISTS (SELECT 1 FROM chat_messages m WHERE m.conversation_id = c.id)""",
        )["c"]
        chats_total = one(
            conn,
            """SELECT COUNT(*) AS c FROM chat_conversations c
               WHERE EXISTS (SELECT 1 FROM chat_messages m WHERE m.conversation_id = c.id)""",
        )["c"]
        chat_unread = one(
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

        completeness = rows(
            conn,
            """
            SELECT l.code, l.label, l.short_label, l.is_enabled, l.is_default,
                   COUNT(t.field_id) AS total,
                   SUM(CASE WHEN TRIM(t.draft_value) != '' THEN 1 ELSE 0 END) AS filled,
                   SUM(CASE WHEN TRIM(t.published_value) != '' THEN 1 ELSE 0 END) AS published
            FROM locales l
            LEFT JOIN translations t ON t.locale = l.code
            GROUP BY l.code
            ORDER BY l.sort_order
            """,
        )

        drafts = one(
            conn,
            """
            SELECT COUNT(*) AS c FROM translations
            WHERE locale IN (SELECT code FROM locales WHERE is_enabled = 1)
              AND draft_value != published_value
            """,
        )["c"]

        recent_forms = rows(
            conn,
            """
            SELECT id, form_type, status, full_name, email, company, payload, created_at
            FROM form_submissions
            ORDER BY datetime(created_at) DESC
            LIMIT 10
            """,
        )
        for row in recent_forms:
            try:
                row["payload"] = strip_file_content(json.loads(row["payload"] or "{}"))
            except (json.JSONDecodeError, TypeError):
                row["payload"] = {}
        recent_activity = rows(
            conn,
            """
            SELECT id, actor, action, entity, detail, created_at
            FROM activity_log
            ORDER BY datetime(created_at) DESC
            LIMIT 10
            """,
        )

        forms_by_type = rows(
            conn,
            """
            SELECT form_type,
                   COUNT(*) AS c,
                   SUM(CASE WHEN status = 'new' THEN 1 ELSE 0 END) AS new_count,
                   SUM(CASE WHEN datetime(created_at) >= datetime(?) THEN 1 ELSE 0 END) AS week_count,
                   SUM(CASE WHEN datetime(created_at) >= datetime(?)
                             AND datetime(created_at) < datetime(?) THEN 1 ELSE 0 END) AS prev_week_count
            FROM form_submissions
            GROUP BY form_type
            ORDER BY c DESC
            """,
            (week_ago_iso, prev_week_start, week_ago_iso),
        )

        forms_by_status = rows(
            conn,
            """
            SELECT status AS name, COUNT(*) AS value
            FROM form_submissions
            GROUP BY status
            """,
        )

        raw_days = rows(
            conn,
            """
            SELECT substr(created_at, 1, 10) AS day, COUNT(*) AS c
            FROM form_submissions
            WHERE datetime(created_at) >= datetime(?)
            GROUP BY day
            ORDER BY day
            """,
            (week_ago_iso,),
        )
        day_map = {row["day"]: row["c"] for row in raw_days}
        forms_by_day = []
        for i in range(7):
            day = week_ago + timedelta(days=i)
            key = _day_key(day)
            forms_by_day.append(
                {
                    "day": key,
                    "label": day.strftime("%a"),
                    "c": day_map.get(key, 0),
                }
            )

        # Build metric cards for primary form types (+ chats)
        type_map = {row["form_type"]: row for row in forms_by_type}
        metric_order = ["apply", "hire", "partner", "book_call", "contact", "newsletter"]
        metrics = []
        for form_type in metric_order:
            row = type_map.get(form_type) or {
                "form_type": form_type,
                "c": 0,
                "new_count": 0,
                "week_count": 0,
                "prev_week_count": 0,
            }
            week = int(row.get("week_count") or 0)
            prev = int(row.get("prev_week_count") or 0)
            if prev > 0:
                delta_pct = round(((week - prev) / prev) * 100, 1)
            elif week > 0:
                delta_pct = 100.0
            else:
                delta_pct = 0.0
            metrics.append(
                {
                    "id": form_type,
                    "label": FORM_LABELS.get(form_type, form_type),
                    "value": int(row.get("c") or 0),
                    "new": int(row.get("new_count") or 0),
                    "week": week,
                    "delta_pct": delta_pct,
                    "to": f"/forms/{form_type}",
                }
            )

        tasks = [
            {
                "id": row["form_type"],
                "label": FORM_LABELS.get(row["form_type"], row["form_type"]),
                "count": int(row.get("new_count") or 0),
                "to": f"/forms/{row['form_type']}",
            }
            for row in forms_by_type
            if int(row.get("new_count") or 0) > 0
        ]
        if chat_unread:
            tasks.insert(
                0,
                {
                    "id": "chat",
                    "label": "Live chat messages",
                    "count": int(chat_unread),
                    "to": "/chat",
                },
            )

        notifications = []
        for row in recent_forms:
            if row["status"] != "new":
                continue
            notifications.append(
                {
                    "id": f"form-{row['id']}",
                    "kind": "form",
                    "title": f"New {FORM_LABELS.get(row['form_type'], row['form_type'])}",
                    "detail": row["full_name"] or row["email"] or "Untitled",
                    "created_at": row["created_at"],
                    "to": f"/forms/{row['form_type']}/{row['id']}",
                }
            )
        # Also pull any other new forms beyond the recent window
        extra_new = rows(
            conn,
            """
            SELECT id, form_type, status, full_name, email, company, created_at
            FROM form_submissions
            WHERE status = 'new'
            ORDER BY datetime(created_at) DESC
            LIMIT 20
            """,
        )
        seen = {item["id"] for item in notifications}
        for row in extra_new:
            key = f"form-{row['id']}"
            if key in seen:
                continue
            notifications.append(
                {
                    "id": key,
                    "kind": "form",
                    "title": f"New {FORM_LABELS.get(row['form_type'], row['form_type'])}",
                    "detail": row["full_name"] or row["email"] or "Untitled",
                    "created_at": row["created_at"],
                    "to": f"/forms/{row['form_type']}/{row['id']}",
                }
            )
        chat_waiting_rooms = rows(
            conn,
            """
            SELECT c.id, c.visitor_name, c.visitor_token, c.updated_at,
                   (SELECT m.body FROM chat_messages m
                     WHERE m.conversation_id = c.id
                     ORDER BY m.id DESC LIMIT 1) AS last_message,
                   (SELECT COUNT(*) FROM chat_messages m
                     WHERE m.conversation_id = c.id
                       AND m.sender = 'visitor'
                       AND m.id > COALESCE(c.admin_last_read_id, 0)) AS unread
            FROM chat_conversations c
            WHERE EXISTS (SELECT 1 FROM chat_messages m WHERE m.conversation_id = c.id)
              AND (SELECT COUNT(*) FROM chat_messages m
                    WHERE m.conversation_id = c.id
                      AND m.sender = 'visitor'
                      AND m.id > COALESCE(c.admin_last_read_id, 0)) > 0
            ORDER BY datetime(c.updated_at) DESC
            LIMIT 10
            """,
        )
        for room in chat_waiting_rooms:
            unread = int(room.get("unread") or 0)
            name = room.get("visitor_name") or "Visitor"
            if name == "Visitor" and room.get("visitor_token"):
                name = f"Guest {str(room['visitor_token'])[-4:].upper()}"
            notifications.insert(
                0,
                {
                    "id": f"chat-{room['id']}",
                    "kind": "chat",
                    "title": "New chat message",
                    "detail": f"{name}: {room.get('last_message') or f'{unread} unread'}",
                    "created_at": room.get("updated_at") or now.isoformat(),
                    "to": "/chat",
                },
            )

        published_fields = one(
            conn,
            """SELECT COUNT(*) AS c FROM translations t
               JOIN locales l ON l.code = t.locale AND l.is_enabled = 1
               WHERE TRIM(t.published_value) != ''""",
        )["c"]
        total_enabled_fields = one(
            conn,
            """SELECT COUNT(*) AS c FROM translations t
               JOIN locales l ON l.code = t.locale AND l.is_enabled = 1""",
        )["c"]
        compliance_pct = round((published_fields / total_enabled_fields) * 100) if total_enabled_fields else 100

    return {
        "pages": pages,
        "fields": fields,
        "forms_new": forms_new,
        "forms_total": forms_total,
        "chats_open": chats_open,
        "chats_total": chats_total,
        "chat_unread": chat_unread,
        "unpublished": drafts,
        "completeness": completeness,
        "recent_forms": recent_forms,
        "recent_activity": recent_activity,
        "forms_by_type": forms_by_type,
        "forms_by_status": forms_by_status,
        "forms_by_day": forms_by_day,
        "metrics": metrics,
        "tasks": tasks,
        "notifications": notifications,
        "notification_count": forms_new + int(chat_unread or 0),
        "compliance_pct": compliance_pct,
        "generated_at": now.isoformat(),
    }

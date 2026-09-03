"""Conversation open/closed rules based on message activity."""

from datetime import datetime, timedelta, timezone

INACTIVE_HOURS = 48


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def inactivity_cutoff_iso(hours: int = INACTIVE_HOURS) -> str:
    return (datetime.now(timezone.utc) - timedelta(hours=hours)).replace(microsecond=0).isoformat()


def close_stale_conversations(conn, hours: int = INACTIVE_HOURS) -> int:
    """
    Close rooms with no messages for `hours`.
    Activity = last chat_messages.created_at (writing), not widget last_seen.
    Does not bump updated_at so sort order still reflects last real activity.
    """
    cutoff = inactivity_cutoff_iso(hours)
    cur = conn.execute(
        """
        UPDATE chat_conversations
           SET status = 'closed'
         WHERE status IN ('open', 'pending')
           AND COALESCE(
                 (SELECT MAX(created_at) FROM chat_messages WHERE conversation_id = chat_conversations.id),
                 created_at
               ) < ?
        """,
        (cutoff,),
    )
    return cur.rowcount or 0


def reopen_on_activity_sql() -> str:
    """Fragment: reopen closed rooms when someone writes again."""
    return "status = CASE WHEN status = 'closed' THEN 'open' ELSE status END"

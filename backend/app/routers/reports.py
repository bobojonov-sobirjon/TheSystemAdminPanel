from fastapi import APIRouter, Depends

from ..chat_status import close_stale_conversations
from ..database import get_db, rows
from ..security import current_user

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("")
def reports(_: dict = Depends(current_user)):
    with get_db() as conn:
        close_stale_conversations(conn)
        forms_by_day = rows(
            conn,
            """
            SELECT substr(created_at, 1, 10) AS day, COUNT(*) AS c
            FROM form_submissions
            GROUP BY day
            ORDER BY day
            """,
        )
        forms_by_type = rows(
            conn,
            """
            SELECT form_type AS name, COUNT(*) AS value
            FROM form_submissions
            GROUP BY form_type
            ORDER BY value DESC
            """,
        )
        forms_by_status = rows(
            conn,
            """
            SELECT status AS name, COUNT(*) AS value
            FROM form_submissions
            GROUP BY status
            """,
        )
        chat_by_status = rows(
            conn,
            """
            SELECT c.status AS name, COUNT(*) AS value
            FROM chat_conversations c
            WHERE EXISTS (SELECT 1 FROM chat_messages m WHERE m.conversation_id = c.id)
            GROUP BY c.status
            """,
        )
        translation_coverage = rows(
            conn,
            """
            SELECT l.code, l.label, l.is_enabled,
                   COUNT(t.field_id) AS total,
                   SUM(CASE WHEN TRIM(t.published_value) != '' THEN 1 ELSE 0 END) AS published,
                   SUM(CASE WHEN TRIM(t.draft_value) != '' THEN 1 ELSE 0 END) AS draft
            FROM locales l
            LEFT JOIN translations t ON t.locale = l.code
            GROUP BY l.code
            ORDER BY l.sort_order
            """,
        )
        page_coverage = rows(
            conn,
            """
            SELECT p.id, p.title, p.group_key, p.path,
                   COUNT(cf.id) AS fields,
                   SUM(CASE WHEN TRIM(en.draft_value) != '' THEN 1 ELSE 0 END) AS en_filled,
                   SUM(CASE WHEN TRIM(ru.draft_value) != '' THEN 1 ELSE 0 END) AS ru_filled
            FROM pages p
            JOIN sections s ON s.page_id = p.id
            JOIN content_fields cf ON cf.section_id = s.id
            LEFT JOIN translations en ON en.field_id = cf.id AND en.locale = 'en'
            LEFT JOIN translations ru ON ru.field_id = cf.id AND ru.locale = 'ru'
            WHERE p.group_key != 'global'
            GROUP BY p.id
            ORDER BY p.sort_order
            """,
        )
    return {
        "forms_by_day": forms_by_day,
        "forms_by_type": forms_by_type,
        "forms_by_status": forms_by_status,
        "chat_by_status": chat_by_status,
        "translation_coverage": translation_coverage,
        "page_coverage": page_coverage,
    }

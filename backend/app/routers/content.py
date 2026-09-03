from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..database import get_db, one, rows
from ..security import current_user

router = APIRouter(prefix="/content", tags=["content"])


class FieldPatch(BaseModel):
    locale: str
    value: str


class PublishBody(BaseModel):
    locale: str | None = None


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@router.patch("/fields/{field_id}")
def patch_field(field_id: int, body: FieldPatch, user: dict = Depends(current_user)):
    with get_db() as conn:
        field = one(conn, "SELECT id FROM content_fields WHERE id = ?", (field_id,))
        if not field:
            raise HTTPException(status_code=404, detail="Field not found")
        locale = one(conn, "SELECT code, is_enabled FROM locales WHERE code = ?", (body.locale,))
        if not locale:
            raise HTTPException(status_code=400, detail="Unknown locale")
        existing = one(
            conn,
            "SELECT field_id FROM translations WHERE field_id = ? AND locale = ?",
            (field_id, body.locale),
        )
        ts = _now()
        if existing:
            conn.execute(
                "UPDATE translations SET draft_value = ?, updated_at = ? WHERE field_id = ? AND locale = ?",
                (body.value, ts, field_id, body.locale),
            )
        else:
            conn.execute(
                """INSERT INTO translations (field_id, locale, draft_value, published_value, updated_at)
                   VALUES (?, ?, ?, '', ?)""",
                (field_id, body.locale, body.value, ts),
            )
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user["email"], "edit", "field", f"field:{field_id} locale:{body.locale}", ts),
        )
        row = one(
            conn,
            """SELECT draft_value, published_value FROM translations WHERE field_id = ? AND locale = ?""",
            (field_id, body.locale),
        )
    return {"ok": True, **row, "has_unpublished": row["draft_value"] != row["published_value"]}


@router.post("/pages/{page_id}/publish")
def publish_page(page_id: int, body: PublishBody | None = None, user: dict = Depends(current_user)):
    locale = (body.locale if body else None) or None
    ts = _now()
    with get_db() as conn:
        page = one(conn, "SELECT id, title FROM pages WHERE id = ?", (page_id,))
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        if locale:
            conn.execute(
                """
                UPDATE translations
                SET published_value = draft_value, updated_at = ?
                WHERE locale = ?
                  AND field_id IN (
                    SELECT cf.id FROM content_fields cf
                    JOIN sections s ON s.id = cf.section_id
                    WHERE s.page_id = ?
                  )
                """,
                (ts, locale, page_id),
            )
        else:
            conn.execute(
                """
                UPDATE translations
                SET published_value = draft_value, updated_at = ?
                WHERE field_id IN (
                    SELECT cf.id FROM content_fields cf
                    JOIN sections s ON s.id = cf.section_id
                    WHERE s.page_id = ?
                  )
                """,
                (ts, page_id),
            )
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user["email"], "publish", "page", f"{page['title']} locale:{locale or 'all'}", ts),
        )
        unpublished = one(
            conn,
            """
            SELECT COUNT(*) AS c FROM translations t
            JOIN content_fields cf ON cf.id = t.field_id
            JOIN sections s ON s.id = cf.section_id
            WHERE s.page_id = ? AND t.draft_value != t.published_value
            """,
            (page_id,),
        )["c"]
    return {"ok": True, "unpublished": unpublished}


@router.post("/pages/{page_id}/discard")
def discard_page(page_id: int, body: PublishBody | None = None, user: dict = Depends(current_user)):
    locale = (body.locale if body else None) or None
    ts = _now()
    with get_db() as conn:
        page = one(conn, "SELECT id, title FROM pages WHERE id = ?", (page_id,))
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        if locale:
            conn.execute(
                """
                UPDATE translations
                SET draft_value = published_value, updated_at = ?
                WHERE locale = ?
                  AND field_id IN (
                    SELECT cf.id FROM content_fields cf
                    JOIN sections s ON s.id = cf.section_id
                    WHERE s.page_id = ?
                  )
                """,
                (ts, locale, page_id),
            )
        else:
            conn.execute(
                """
                UPDATE translations
                SET draft_value = published_value, updated_at = ?
                WHERE field_id IN (
                    SELECT cf.id FROM content_fields cf
                    JOIN sections s ON s.id = cf.section_id
                    WHERE s.page_id = ?
                  )
                """,
                (ts, page_id),
            )
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user["email"], "discard", "page", f"{page['title']} locale:{locale or 'all'}", ts),
        )
    return {"ok": True}


@router.get("/draft-bundle")
def draft_bundle(locale: str = "en", _: dict = Depends(current_user)):
    with get_db() as conn:
        enabled = one(conn, "SELECT code FROM locales WHERE code = ? AND is_enabled = 1", (locale,))
        if not enabled:
            default = one(conn, "SELECT code FROM locales WHERE is_default = 1")
            locale = (default or {}).get("code") or "en"
        fallback_row = one(conn, "SELECT value FROM settings WHERE key = 'fallback_locale'")
        fallback = (fallback_row or {}).get("value") or "en"
        pages = rows(conn, "SELECT slug FROM pages ORDER BY sort_order, id")
        content = {}
        for page in pages:
            fields = rows(
                conn,
                """
                SELECT s.key AS section_key,
                       cf.field_key,
                       COALESCE(
                         NULLIF(TRIM(t.draft_value), ''),
                         NULLIF(TRIM(tf.draft_value), ''),
                         NULLIF(TRIM(tf.published_value), ''),
                         ''
                       ) AS value
                FROM pages p
                JOIN sections s ON s.page_id = p.id
                JOIN content_fields cf ON cf.section_id = s.id
                LEFT JOIN translations t ON t.field_id = cf.id AND t.locale = ?
                LEFT JOIN translations tf ON tf.field_id = cf.id AND tf.locale = ?
                WHERE p.slug = ?
                ORDER BY s.sort_order, cf.sort_order
                """,
                (locale, fallback, page["slug"]),
            )
            data = {}
            for item in fields:
                data[f"{item['section_key']}.{item['field_key']}"] = item["value"]
            content[page["slug"]] = data
    return {"locale": locale, "fallback": fallback, "content": content}


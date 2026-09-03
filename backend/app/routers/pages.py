from fastapi import APIRouter, Depends, HTTPException

from ..database import get_db, one, rows
from ..security import current_user

router = APIRouter(prefix="/pages", tags=["pages"])

GROUP_LABELS = {
    "home": "Home",
    "businesses": "For Businesses",
    "professionals": "For Professionals",
    "academy": "Academy",
    "resources": "Resources",
    "success": "Success Stories",
    "about": "About",
    "global": "Shared content",
}


def _completeness(conn, page_id: int) -> list[dict]:
    return rows(
        conn,
        """
        SELECT l.code,
               COUNT(cf.id) AS total,
               SUM(CASE WHEN TRIM(t.draft_value) != '' THEN 1 ELSE 0 END) AS filled,
               SUM(CASE WHEN t.draft_value != t.published_value THEN 1 ELSE 0 END) AS unpublished
        FROM locales l
        JOIN sections s ON s.page_id = ?
        JOIN content_fields cf ON cf.section_id = s.id
        LEFT JOIN translations t ON t.field_id = cf.id AND t.locale = l.code
        WHERE l.is_enabled = 1
        GROUP BY l.code
        ORDER BY l.sort_order
        """,
        (page_id,),
    )


@router.get("")
def list_pages(group: str | None = None, _: dict = Depends(current_user)):
    sql = "SELECT id, slug, path, group_key, title, sort_order FROM pages"
    params: tuple = ()
    if group:
        sql += " WHERE group_key = ?"
        params = (group,)
    sql += " ORDER BY sort_order, id"
    with get_db() as conn:
        pages = rows(conn, sql, params)
        for page in pages:
            page["completeness"] = _completeness(conn, page["id"])
            page["sections_count"] = one(
                conn, "SELECT COUNT(*) AS c FROM sections WHERE page_id = ?", (page["id"],)
            )["c"]
            page["fields_count"] = one(
                conn,
                """
                SELECT COUNT(*) AS c FROM content_fields cf
                JOIN sections s ON s.id = cf.section_id
                WHERE s.page_id = ?
                """,
                (page["id"],),
            )["c"]
    groups = []
    seen = []
    for page in pages:
        key = page["group_key"]
        if key in seen:
            continue
        seen.append(key)
        groups.append({"key": key, "label": GROUP_LABELS.get(key, key)})
    return {"groups": groups, "pages": pages}


@router.get("/{page_id}")
def get_page(page_id: int, locale: str = "en", mode: str = "draft", _: dict = Depends(current_user)):
    if mode not in ("draft", "published"):
        raise HTTPException(status_code=400, detail="mode must be draft or published")
    value_col = "draft_value" if mode == "draft" else "published_value"
    with get_db() as conn:
        page = one(
            conn,
            "SELECT id, slug, path, group_key, title, sort_order FROM pages WHERE id = ?",
            (page_id,),
        )
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        locales = rows(conn, "SELECT code, label, short_label, is_default, is_enabled FROM locales ORDER BY sort_order")
        fallback = one(conn, "SELECT value FROM settings WHERE key = 'fallback_locale'")
        fallback_code = (fallback or {}).get("value") or "en"
        sections = rows(
            conn,
            "SELECT id, key, title, kind, sort_order FROM sections WHERE page_id = ? ORDER BY sort_order",
            (page_id,),
        )
        for section in sections:
            fields = rows(
                conn,
                """
                SELECT cf.id, cf.field_key, cf.label, cf.field_type, cf.sort_order,
                       COALESCE(t_cur.draft_value, '') AS draft_value,
                       COALESCE(t_cur.published_value, '') AS published_value,
                       COALESCE(t_fb.draft_value, t_fb.published_value, '') AS fallback_value
                FROM content_fields cf
                LEFT JOIN translations t_cur ON t_cur.field_id = cf.id AND t_cur.locale = ?
                LEFT JOIN translations t_fb ON t_fb.field_id = cf.id AND t_fb.locale = ?
                WHERE cf.section_id = ?
                ORDER BY cf.sort_order
                """,
                (locale, fallback_code, section["id"]),
            )
            for field in fields:
                current = field[value_col]
                field["value"] = current if current.strip() else field["fallback_value"]
                field["is_fallback"] = not current.strip() and bool(field["fallback_value"])
                field["has_unpublished"] = field["draft_value"] != field["published_value"]
            section["fields"] = fields
        page["sections"] = sections
        page["locales"] = locales
        page["completeness"] = _completeness(conn, page_id)
        page["active_locale"] = locale
        page["mode"] = mode
        page["group_label"] = GROUP_LABELS.get(page["group_key"], page["group_key"])
    return page

from fastapi import APIRouter, HTTPException, Query

from ..database import get_db, one, rows

router = APIRouter(prefix="/public", tags=["public-content"])


def _fallback_locale(conn) -> str:
    row = one(conn, "SELECT value FROM settings WHERE key = 'fallback_locale'")
    return (row or {}).get("value") or "en"


def _page_map(conn, slug: str, locale: str, fallback: str) -> dict:
    fields = rows(
        conn,
        """
        SELECT s.key AS section_key,
               cf.field_key,
               COALESCE(NULLIF(TRIM(t.published_value), ''), NULLIF(TRIM(tf.published_value), ''), '') AS value
        FROM pages p
        JOIN sections s ON s.page_id = p.id
        JOIN content_fields cf ON cf.section_id = s.id
        LEFT JOIN translations t ON t.field_id = cf.id AND t.locale = ?
        LEFT JOIN translations tf ON tf.field_id = cf.id AND tf.locale = ?
        WHERE p.slug = ?
        ORDER BY s.sort_order, cf.sort_order
        """,
        (locale, fallback, slug),
    )
    data = {}
    for item in fields:
        data[f"{item['section_key']}.{item['field_key']}"] = item["value"]
    return data


@router.get("/content")
def public_content(locale: str = Query("en")):
    with get_db() as conn:
        enabled = one(conn, "SELECT code FROM locales WHERE code = ? AND is_enabled = 1", (locale,))
        if not enabled:
            default = one(conn, "SELECT code FROM locales WHERE is_default = 1")
            locale = (default or {}).get("code") or "en"
        fallback = _fallback_locale(conn)
        pages = rows(conn, "SELECT slug, path, title, group_key FROM pages ORDER BY sort_order, id")
        locales = rows(
            conn,
            "SELECT code, label, short_label, is_default FROM locales WHERE is_enabled = 1 ORDER BY sort_order",
        )
        site_name = one(conn, "SELECT value FROM settings WHERE key = 'site_name'")
        content = {}
        for page in pages:
            content[page["slug"]] = _page_map(conn, page["slug"], locale, fallback)
    return {
        "locale": locale,
        "fallback": fallback,
        "site_name": (site_name or {}).get("value") or "THE SYSTEM",
        "locales": locales,
        "pages": {row["slug"]: {"path": row["path"], "title": row["title"], "group": row["group_key"]} for row in pages},
        "content": content,
    }


@router.get("/content/pages/{slug}")
def public_page(slug: str, locale: str = Query("en")):
    with get_db() as conn:
        page = one(conn, "SELECT id, slug, path, title FROM pages WHERE slug = ?", (slug,))
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        fallback = _fallback_locale(conn)
        return {
            "slug": page["slug"],
            "path": page["path"],
            "title": page["title"],
            "locale": locale,
            "fields": _page_map(conn, slug, locale, fallback),
        }

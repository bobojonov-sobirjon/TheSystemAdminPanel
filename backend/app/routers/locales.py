from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..database import get_db, one, rows
from ..security import current_user

router = APIRouter(prefix="/locales", tags=["locales"])


class LocalePatch(BaseModel):
    is_enabled: bool | None = None
    is_default: bool | None = None


@router.get("")
def list_locales(_: dict = Depends(current_user)):
    with get_db() as conn:
        locales = rows(
            conn,
            """
            SELECT l.code, l.label, l.short_label, l.is_default, l.is_enabled, l.sort_order,
                   COUNT(t.field_id) AS total,
                   SUM(CASE WHEN TRIM(t.draft_value) != '' THEN 1 ELSE 0 END) AS filled,
                   SUM(CASE WHEN TRIM(t.published_value) != '' THEN 1 ELSE 0 END) AS published,
                   SUM(CASE WHEN t.draft_value != t.published_value THEN 1 ELSE 0 END) AS unpublished
            FROM locales l
            LEFT JOIN translations t ON t.locale = l.code
            GROUP BY l.code
            ORDER BY l.sort_order
            """,
        )
    return locales


@router.patch("/{code}")
def patch_locale(code: str, body: LocalePatch, _: dict = Depends(current_user)):
    with get_db() as conn:
        locale = one(conn, "SELECT code, is_default FROM locales WHERE code = ?", (code,))
        if not locale:
            raise HTTPException(status_code=404, detail="Locale not found")
        if body.is_enabled is not None:
            if locale["is_default"] and not body.is_enabled:
                raise HTTPException(status_code=400, detail="Default language cannot be disabled")
            conn.execute("UPDATE locales SET is_enabled = ? WHERE code = ?", (1 if body.is_enabled else 0, code))
        if body.is_default:
            conn.execute("UPDATE locales SET is_default = 0")
            conn.execute("UPDATE locales SET is_default = 1, is_enabled = 1 WHERE code = ?", (code,))
            conn.execute("UPDATE settings SET value = ? WHERE key = 'default_locale'", (code,))
        row = one(
            conn,
            "SELECT code, label, short_label, is_default, is_enabled, sort_order FROM locales WHERE code = ?",
            (code,),
        )
    return row

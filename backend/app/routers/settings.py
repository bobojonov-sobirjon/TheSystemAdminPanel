from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..database import get_db, one, rows
from ..security import current_user

router = APIRouter(prefix="/settings", tags=["settings"])


class SettingsBody(BaseModel):
    site_name: str | None = None
    default_locale: str | None = None
    fallback_locale: str | None = None
    full_name: str | None = None


@router.get("")
def get_settings(user: dict = Depends(current_user)):
    with get_db() as conn:
        items = rows(conn, "SELECT key, value FROM settings")
        locales = rows(
            conn,
            "SELECT code, label, short_label, is_default, is_enabled FROM locales ORDER BY sort_order",
        )
    data = {row["key"]: row["value"] for row in items}
    data["user"] = user
    data["locales"] = locales
    return data


@router.patch("")
def patch_settings(body: SettingsBody, user: dict = Depends(current_user)):
    with get_db() as conn:
        if body.site_name is not None:
            conn.execute("UPDATE settings SET value = ? WHERE key = 'site_name'", (body.site_name.strip(),))
        if body.default_locale:
            locale = one(conn, "SELECT code FROM locales WHERE code = ?", (body.default_locale,))
            if not locale:
                raise HTTPException(status_code=400, detail="Unknown locale")
            conn.execute("UPDATE locales SET is_default = 0")
            conn.execute("UPDATE locales SET is_default = 1, is_enabled = 1 WHERE code = ?", (body.default_locale,))
            conn.execute("UPDATE settings SET value = ? WHERE key = 'default_locale'", (body.default_locale,))
        if body.fallback_locale:
            locale = one(conn, "SELECT code FROM locales WHERE code = ?", (body.fallback_locale,))
            if not locale:
                raise HTTPException(status_code=400, detail="Unknown locale")
            conn.execute("UPDATE settings SET value = ? WHERE key = 'fallback_locale'", (body.fallback_locale,))
        if body.full_name is not None:
            name = body.full_name.strip()
            if not name:
                raise HTTPException(status_code=400, detail="Name cannot be empty")
            conn.execute("UPDATE users SET full_name = ? WHERE id = ?", (name, user["id"]))
            user = {**user, "full_name": name}
        items = rows(conn, "SELECT key, value FROM settings")
    data = {row["key"]: row["value"] for row in items}
    data["user"] = user
    return data

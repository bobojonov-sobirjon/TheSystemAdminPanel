import base64
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, UploadFile
from pydantic import BaseModel

from ..config import DATA_DIR
from ..database import get_db, one

router = APIRouter(prefix="/public", tags=["public-forms"])

FORM_TYPES = {
    "hire": "hire",
    "apply": "apply",
    "contact": "contact",
    "partner": "partner",
    "dispatch": "dispatch",
    "home_service": "home_service",
    "homeservice": "home_service",
    "book_call": "book_call",
    "book": "book_call",
    "newsletter": "newsletter",
}

ALLOWED_FILE_EXT = {
    ".pdf",
    ".doc",
    ".docx",
    ".txt",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".mp3",
    ".mp4",
    ".webm",
}
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_INLINE_BYTES = 5 * 1024 * 1024
UPLOAD_ROOT = DATA_DIR / "uploads" / "forms"


class PublicFormBody(BaseModel):
    form_type: str
    full_name: str = ""
    email: str = ""
    company: str = ""
    payload: dict = {}
    page_url: str = ""
    locale: str = ""


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _safe_filename(name: str) -> str:
    original = Path(name or "file")
    stem = re.sub(r"[^\w.\-]+", "_", original.stem, flags=re.UNICODE).strip("._") or "file"
    ext = original.suffix.lower()
    if ext not in ALLOWED_FILE_EXT:
        ext = ""
    return f"{stem[:80]}{ext[:8]}"


async def _read_upload(upload: UploadFile) -> bytes | None:
    if not upload or not upload.filename:
        return None
    data = await upload.read()
    if not data or len(data) > MAX_FILE_BYTES:
        return None
    ext = Path(upload.filename).suffix.lower()
    if ext and ext not in ALLOWED_FILE_EXT:
        return None
    return data


def _insert_submission(form_type: str, name: str, email: str, company: str, payload: dict) -> dict:
    ts = _now()
    with get_db() as conn:
        cur = conn.execute(
            """INSERT INTO form_submissions
               (form_type, status, full_name, email, company, payload, created_at)
               VALUES (?, 'new', ?, ?, ?, ?, ?)""",
            (
                form_type,
                name or "Guest",
                email,
                company,
                json.dumps(payload, ensure_ascii=False),
                ts,
            ),
        )
        return one(
            conn,
            "SELECT id, form_type, status, created_at FROM form_submissions WHERE id = ?",
            (cur.lastrowid,),
        )


def _update_payload(form_id: int, payload: dict) -> None:
    with get_db() as conn:
        conn.execute(
            "UPDATE form_submissions SET payload = ? WHERE id = ?",
            (json.dumps(payload, ensure_ascii=False), form_id),
        )


@router.post("/forms")
async def submit_form(request: Request):
    content_type = (request.headers.get("content-type") or "").lower()
    uploads: list[tuple[str, UploadFile, bytes]] = []

    if "multipart/form-data" in content_type:
        form = await request.form()
        form_type_raw = str(form.get("form_type") or "")
        name = str(form.get("full_name") or "").strip()
        email = str(form.get("email") or "").strip()
        company = str(form.get("company") or "").strip()
        page_url = str(form.get("page_url") or "").strip()
        locale = str(form.get("locale") or "").strip()
        try:
            payload = json.loads(str(form.get("payload") or "{}"))
        except json.JSONDecodeError:
            payload = {}
        if not isinstance(payload, dict):
            payload = {}
        for key, value in form.multi_items():
            if not hasattr(value, "filename"):
                continue
            data = await _read_upload(value)
            if data:
                uploads.append((str(key), value, data))
    else:
        body = PublicFormBody.model_validate(await request.json())
        form_type_raw = body.form_type
        name = (body.full_name or "").strip()
        email = (body.email or "").strip()
        company = (body.company or "").strip()
        page_url = (body.page_url or "").strip()
        locale = (body.locale or "").strip()
        payload = dict(body.payload or {})

    form_type = FORM_TYPES.get((form_type_raw or "").strip().lower().replace("-", "_"))
    if not form_type:
        raise HTTPException(status_code=400, detail="Unknown form type")
    if not name and not email:
        raise HTTPException(status_code=400, detail="Name or email is required")
    if page_url:
        payload.setdefault("page_url", page_url)
    if locale:
        payload.setdefault("locale", locale)
    if form_type == "newsletter" and not name:
        name = "Newsletter subscriber"

    item = _insert_submission(form_type, name, email, company, payload)

    if uploads:
        folder = UPLOAD_ROOT / str(item["id"])
        folder.mkdir(parents=True, exist_ok=True)
        for key, upload, data in uploads:
            stored = f"{key}__{_safe_filename(upload.filename)}"
            dest = folder / stored
            dest.write_bytes(data)
            meta = {
                "name": Path(upload.filename).name,
                "size": len(data),
                "stored": stored,
            }
            if len(data) <= MAX_INLINE_BYTES:
                meta["content_base64"] = base64.b64encode(data).decode("ascii")
            payload[key] = meta
        _update_payload(item["id"], payload)

    return {"ok": True, "id": item["id"], "status": "new"}

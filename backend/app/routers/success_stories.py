import json
import re
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from ..config import DATA_DIR
from ..database import get_db, one, rows
from ..security import current_user

router = APIRouter(tags=["success-stories"])

UPLOAD_ROOT = DATA_DIR / "uploads" / "stories"
CATEGORIES = {
    "Placement Stories",
    "Career Growth",
    "Business Impact",
    "Hiring Success",
}
AUDIENCES = {"For Professionals", "For Businesses"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return slug[:80] or f"story-{uuid.uuid4().hex[:8]}"


def _parse_skills(raw) -> list[str]:
    if isinstance(raw, list):
        return [str(x).strip() for x in raw if str(x).strip()]
    if isinstance(raw, str) and raw.strip():
        try:
            data = json.loads(raw)
            if isinstance(data, list):
                return [str(x).strip() for x in data if str(x).strip()]
        except json.JSONDecodeError:
            pass
        return [part.strip() for part in raw.split(",") if part.strip()]
    return []


def _normalize(item: dict) -> dict:
    item = dict(item)
    item["is_active"] = bool(item.get("is_active"))
    item["is_featured"] = bool(item.get("is_featured"))
    item["remote"] = bool(item.get("remote", 1))
    item["hired_weeks"] = int(item.get("hired_weeks") or 0)
    item["trained_weeks"] = int(item.get("trained_weeks") or 0)
    item["impact"] = int(item.get("impact") or 0)
    item["sort_order"] = int(item.get("sort_order") or 0)
    try:
        item["skills"] = json.loads(item.get("skills") or "[]")
    except (json.JSONDecodeError, TypeError):
        item["skills"] = _parse_skills(item.get("skills"))
    # Aliases for the public site UI
    item["featured"] = item["is_featured"]
    item["hiredWeeks"] = item["hired_weeks"]
    item["trainedWeeks"] = item["trained_weeks"]
    item["date"] = item.get("story_date") or ""
    item["image"] = item.get("image_url") or ""
    return item


def _unique_slug(conn, slug: str, exclude_id: int | None = None) -> str:
    base = _slugify(slug)
    candidate = base
    n = 2
    while True:
        if exclude_id is None:
            exists = one(conn, "SELECT id FROM success_stories WHERE slug = ?", (candidate,))
        else:
            exists = one(
                conn,
                "SELECT id FROM success_stories WHERE slug = ? AND id != ?",
                (candidate, exclude_id),
            )
        if not exists:
            return candidate
        candidate = f"{base}-{n}"
        n += 1


async def _save_image(upload: UploadFile | None) -> str | None:
    if not upload or not upload.filename:
        return None
    ext = Path(upload.filename).suffix.lower()
    if ext not in IMAGE_EXTS:
        raise HTTPException(400, "Image must be jpg, png, webp, or gif")
    data = await upload.read()
    if not data:
        return None
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(400, "Image too large (max 8MB)")
    UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_ROOT / name
    path.write_bytes(data)
    return f"/api/public/media/stories/{name}"


class StoryBody(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    slug: str | None = None
    category: str = "Placement Stories"
    audience: str = "For Professionals"
    summary: str = ""
    body: str = ""
    name: str = ""
    role: str = ""
    quote: str = ""
    image_url: str = ""
    hired_weeks: int = 4
    trained_weeks: int = 4
    remote: bool = True
    skills: list[str] = Field(default_factory=list)
    story_date: str = ""
    impact: int = 80
    is_featured: bool = False
    is_active: bool = True
    sort_order: int = 0


def _validate(category: str, audience: str) -> None:
    if category not in CATEGORIES:
        raise HTTPException(400, f"category must be one of: {', '.join(sorted(CATEGORIES))}")
    if audience not in AUDIENCES:
        raise HTTPException(400, f"audience must be one of: {', '.join(sorted(AUDIENCES))}")


@router.get("/success-stories")
def admin_list(
    category: str | None = None,
    audience: str | None = None,
    active: str | None = None,
    q: str | None = None,
    _user=Depends(current_user),
):
    sql = "SELECT * FROM success_stories WHERE 1=1"
    params: list = []
    if category in CATEGORIES:
        sql += " AND category = ?"
        params.append(category)
    if audience in AUDIENCES:
        sql += " AND audience = ?"
        params.append(audience)
    if active in ("1", "0", "true", "false"):
        sql += " AND is_active = ?"
        params.append(1 if active in ("1", "true") else 0)
    if q and q.strip():
        sql += " AND (title LIKE ? OR name LIKE ? OR role LIKE ? OR summary LIKE ?)"
        like = f"%{q.strip()}%"
        params.extend([like, like, like, like])
    sql += " ORDER BY is_featured DESC, sort_order ASC, story_date DESC, id DESC"
    with get_db() as conn:
        items = [_normalize(item) for item in rows(conn, sql, tuple(params))]
    return {
        "items": items,
        "total": len(items),
        "counts": {
            "all": len(items),
            "active": sum(1 for i in items if i["is_active"]),
            "inactive": sum(1 for i in items if not i["is_active"]),
            "featured": sum(1 for i in items if i["is_featured"]),
        },
        "meta": {
            "categories": sorted(CATEGORIES),
            "audiences": sorted(AUDIENCES),
        },
    }


@router.get("/success-stories/{story_id}")
def admin_get(story_id: int, _user=Depends(current_user)):
    with get_db() as conn:
        item = one(conn, "SELECT * FROM success_stories WHERE id = ?", (story_id,))
    if not item:
        raise HTTPException(404, "Story not found")
    return _normalize(item)


@router.post("/success-stories", status_code=201)
async def admin_create(
    title: str = Form(...),
    slug: str = Form(""),
    category: str = Form("Placement Stories"),
    audience: str = Form("For Professionals"),
    summary: str = Form(""),
    body: str = Form(""),
    name: str = Form(""),
    role: str = Form(""),
    quote: str = Form(""),
    image_url: str = Form(""),
    hired_weeks: int = Form(4),
    trained_weeks: int = Form(4),
    remote: bool = Form(True),
    skills: str = Form(""),
    story_date: str = Form(""),
    impact: int = Form(80),
    is_featured: bool = Form(False),
    is_active: bool = Form(True),
    sort_order: int = Form(0),
    image: UploadFile | None = File(None),
    user=Depends(current_user),
):
    _validate(category, audience)
    uploaded = await _save_image(image)
    final_image = uploaded or (image_url or "").strip()
    skill_list = _parse_skills(skills)
    now = _now()
    with get_db() as conn:
        final_slug = _unique_slug(conn, slug or title)
        if is_featured:
            conn.execute("UPDATE success_stories SET is_featured = 0")
        cur = conn.execute(
            """
            INSERT INTO success_stories (
              slug, title, category, audience, summary, body, name, role, quote, image_url,
              hired_weeks, trained_weeks, remote, skills, story_date, impact,
              is_featured, is_active, sort_order, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                final_slug,
                title.strip(),
                category,
                audience,
                summary.strip(),
                body.strip(),
                name.strip(),
                role.strip(),
                quote.strip(),
                final_image,
                int(hired_weeks),
                int(trained_weeks),
                1 if remote else 0,
                json.dumps(skill_list),
                (story_date or now[:10]).strip(),
                int(impact),
                1 if is_featured else 0,
                1 if is_active else 0,
                int(sort_order),
                now,
                now,
            ),
        )
        story_id = cur.lastrowid
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user.get("email") or "admin", "create", "success_story", f"Created story #{story_id}", now),
        )
        item = one(conn, "SELECT * FROM success_stories WHERE id = ?", (story_id,))
    return _normalize(item)


@router.patch("/success-stories/{story_id}")
async def admin_patch(
    story_id: int,
    title: str | None = Form(None),
    slug: str | None = Form(None),
    category: str | None = Form(None),
    audience: str | None = Form(None),
    summary: str | None = Form(None),
    body: str | None = Form(None),
    name: str | None = Form(None),
    role: str | None = Form(None),
    quote: str | None = Form(None),
    image_url: str | None = Form(None),
    hired_weeks: int | None = Form(None),
    trained_weeks: int | None = Form(None),
    remote: bool | None = Form(None),
    skills: str | None = Form(None),
    story_date: str | None = Form(None),
    impact: int | None = Form(None),
    is_featured: bool | None = Form(None),
    is_active: bool | None = Form(None),
    sort_order: int | None = Form(None),
    image: UploadFile | None = File(None),
    user=Depends(current_user),
):
    uploaded = await _save_image(image)
    with get_db() as conn:
        item = one(conn, "SELECT * FROM success_stories WHERE id = ?", (story_id,))
        if not item:
            raise HTTPException(404, "Story not found")

        next_category = category if category is not None else item["category"]
        next_audience = audience if audience is not None else item["audience"]
        _validate(next_category, next_audience)

        next_slug = item["slug"]
        if slug is not None and slug.strip():
            next_slug = _unique_slug(conn, slug, exclude_id=story_id)
        elif title is not None and title.strip() and not item["slug"]:
            next_slug = _unique_slug(conn, title, exclude_id=story_id)

        if is_featured is True:
            conn.execute("UPDATE success_stories SET is_featured = 0 WHERE id != ?", (story_id,))

        final_image = item["image_url"]
        if uploaded:
            final_image = uploaded
        elif image_url is not None:
            final_image = image_url.strip()

        data = {
            "title": title.strip() if title is not None else item["title"],
            "slug": next_slug,
            "category": next_category,
            "audience": next_audience,
            "summary": summary.strip() if summary is not None else item["summary"],
            "body": body.strip() if body is not None else item["body"],
            "name": name.strip() if name is not None else item["name"],
            "role": role.strip() if role is not None else item["role"],
            "quote": quote.strip() if quote is not None else item["quote"],
            "image_url": final_image,
            "hired_weeks": int(hired_weeks) if hired_weeks is not None else item["hired_weeks"],
            "trained_weeks": int(trained_weeks) if trained_weeks is not None else item["trained_weeks"],
            "remote": (1 if remote else 0) if remote is not None else item["remote"],
            "skills": json.dumps(_parse_skills(skills)) if skills is not None else item["skills"],
            "story_date": story_date.strip() if story_date is not None else item["story_date"],
            "impact": int(impact) if impact is not None else item["impact"],
            "is_featured": (1 if is_featured else 0) if is_featured is not None else item["is_featured"],
            "is_active": (1 if is_active else 0) if is_active is not None else item["is_active"],
            "sort_order": int(sort_order) if sort_order is not None else item["sort_order"],
            "updated_at": _now(),
        }

        conn.execute(
            """
            UPDATE success_stories SET
              title=?, slug=?, category=?, audience=?, summary=?, body=?, name=?, role=?, quote=?, image_url=?,
              hired_weeks=?, trained_weeks=?, remote=?, skills=?, story_date=?, impact=?,
              is_featured=?, is_active=?, sort_order=?, updated_at=?
            WHERE id=?
            """,
            (
                data["title"], data["slug"], data["category"], data["audience"], data["summary"], data["body"],
                data["name"], data["role"], data["quote"], data["image_url"], data["hired_weeks"],
                data["trained_weeks"], data["remote"], data["skills"], data["story_date"], data["impact"],
                data["is_featured"], data["is_active"], data["sort_order"], data["updated_at"], story_id,
            ),
        )
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user.get("email") or "admin", "update", "success_story", f"Updated story #{story_id}", data["updated_at"]),
        )
        updated = one(conn, "SELECT * FROM success_stories WHERE id = ?", (story_id,))
    return _normalize(updated)


@router.delete("/success-stories/{story_id}")
def admin_delete(story_id: int, user=Depends(current_user)):
    with get_db() as conn:
        item = one(conn, "SELECT * FROM success_stories WHERE id = ?", (story_id,))
        if not item:
            raise HTTPException(404, "Story not found")
        conn.execute("DELETE FROM success_stories WHERE id = ?", (story_id,))
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user.get("email") or "admin", "delete", "success_story", f"Deleted story #{story_id}: {item['title']}", _now()),
        )
    return {"ok": True}


@router.get("/public/success-stories")
def public_list(
    category: str | None = Query(default=None),
    audience: str | None = None,
    q: str | None = None,
):
    sql = "SELECT * FROM success_stories WHERE is_active = 1"
    params: list = []
    if category in CATEGORIES:
        sql += " AND category = ?"
        params.append(category)
    if audience in AUDIENCES:
        sql += " AND audience = ?"
        params.append(audience)
    if q and q.strip():
        sql += " AND (title LIKE ? OR name LIKE ? OR role LIKE ? OR summary LIKE ? OR skills LIKE ?)"
        like = f"%{q.strip()}%"
        params.extend([like, like, like, like, like])
    sql += " ORDER BY is_featured DESC, sort_order ASC, story_date DESC, id DESC"
    with get_db() as conn:
        items = [_normalize(item) for item in rows(conn, sql, tuple(params))]
    return {
        "items": items,
        "total": len(items),
        "meta": {
            "categories": sorted(CATEGORIES),
            "audiences": sorted(AUDIENCES),
            "filters": ["All Stories", *sorted(AUDIENCES), *sorted(CATEGORIES)],
        },
    }


@router.get("/public/success-stories/{story_ref}")
def public_get(story_ref: str):
    with get_db() as conn:
        item = None
        if str(story_ref).isdigit():
            item = one(
                conn,
                "SELECT * FROM success_stories WHERE id = ? AND is_active = 1",
                (int(story_ref),),
            )
        if not item:
            item = one(
                conn,
                "SELECT * FROM success_stories WHERE slug = ? AND is_active = 1",
                (story_ref,),
            )
    if not item:
        raise HTTPException(404, "Story not found")
    return _normalize(item)


@router.get("/public/media/stories/{filename}")
def public_story_media(filename: str):
    safe = Path(filename).name
    path = (UPLOAD_ROOT / safe).resolve()
    root = UPLOAD_ROOT.resolve()
    if not str(path).startswith(str(root)) or not path.is_file():
        raise HTTPException(404, "File not found")
    return FileResponse(path)

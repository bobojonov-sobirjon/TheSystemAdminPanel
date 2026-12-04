from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from ..database import get_db, one, rows
from ..security import current_user

router = APIRouter(tags=["jobs"])

JOB_TYPES = {"remote", "talent"}
EMPLOYMENT_TYPES = {"full-time", "part-time", "contract", "internship"}


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _normalize(item: dict) -> dict:
    out = dict(item)
    if "is_active" in out:
        out["is_active"] = bool(out.get("is_active"))
    out["job_type_label"] = "Talent Role" if out.get("job_type") == "talent" else "Remote Job"
    return out


class JobBody(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    job_type: str
    is_active: bool = True
    location: str = Field(default="Remote", max_length=120)
    employment_type: str = "full-time"
    description: str = Field(default="", max_length=4000)
    sort_order: int = 0


class JobPatch(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=160)
    job_type: str | None = None
    is_active: bool | None = None
    location: str | None = Field(default=None, max_length=120)
    employment_type: str | None = None
    description: str | None = Field(default=None, max_length=4000)
    sort_order: int | None = None


def _validate(body: JobBody | JobPatch, *, partial: bool = False) -> None:
    if body.job_type is not None and body.job_type not in JOB_TYPES:
        raise HTTPException(400, "job_type must be remote or talent")
    if body.employment_type is not None and body.employment_type not in EMPLOYMENT_TYPES:
        raise HTTPException(400, "Invalid employment_type")
    if not partial and (not body.title or not str(body.title).strip()):
        raise HTTPException(400, "title is required")


@router.get("/jobs")
def admin_list_jobs(
    job_type: str | None = None,
    active: str | None = None,
    q: str | None = None,
    _user=Depends(current_user),
):
    sql = "SELECT * FROM jobs WHERE 1=1"
    params: list = []
    if job_type in JOB_TYPES:
        sql += " AND job_type = ?"
        params.append(job_type)
    if active in ("1", "0", "true", "false"):
        sql += " AND is_active = ?"
        params.append(1 if active in ("1", "true") else 0)
    if q and q.strip():
        sql += " AND (title LIKE ? OR location LIKE ? OR description LIKE ?)"
        like = f"%{q.strip()}%"
        params.extend([like, like, like])
    sql += " ORDER BY sort_order ASC, updated_at DESC, id DESC"
    with get_db() as conn:
        items = [_normalize(item) for item in rows(conn, sql, tuple(params))]
    return {
        "items": items,
        "total": len(items),
        "counts": {
            "all": len(items),
            "remote": sum(1 for i in items if i["job_type"] == "remote"),
            "talent": sum(1 for i in items if i["job_type"] == "talent"),
            "active": sum(1 for i in items if i["is_active"]),
            "inactive": sum(1 for i in items if not i["is_active"]),
        },
    }


@router.get("/jobs/{job_id}")
def admin_get_job(job_id: int, _user=Depends(current_user)):
    with get_db() as conn:
        item = one(conn, "SELECT * FROM jobs WHERE id = ?", (job_id,))
    if not item:
        raise HTTPException(404, "Job not found")
    return _normalize(item)


@router.post("/jobs", status_code=201)
def admin_create_job(body: JobBody, user=Depends(current_user)):
    _validate(body)
    now = _now()
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO jobs (title, job_type, is_active, location, employment_type, description, sort_order, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                body.title.strip(),
                body.job_type,
                1 if body.is_active else 0,
                (body.location or "Remote").strip(),
                body.employment_type,
                (body.description or "").strip(),
                body.sort_order,
                now,
                now,
            ),
        )
        job_id = cur.lastrowid
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user.get("email") or "admin", "create", "job", f"Created job #{job_id}: {body.title.strip()}", now),
        )
        item = one(conn, "SELECT * FROM jobs WHERE id = ?", (job_id,))
    return _normalize(item)


@router.patch("/jobs/{job_id}")
def admin_patch_job(job_id: int, body: JobPatch, user=Depends(current_user)):
    _validate(body, partial=True)
    with get_db() as conn:
        item = one(conn, "SELECT * FROM jobs WHERE id = ?", (job_id,))
        if not item:
            raise HTTPException(404, "Job not found")

        data = {
            "title": body.title.strip() if body.title is not None else item["title"],
            "job_type": body.job_type if body.job_type is not None else item["job_type"],
            "is_active": (1 if body.is_active else 0) if body.is_active is not None else item["is_active"],
            "location": body.location.strip() if body.location is not None else item["location"],
            "employment_type": body.employment_type if body.employment_type is not None else item["employment_type"],
            "description": body.description.strip() if body.description is not None else item["description"],
            "sort_order": body.sort_order if body.sort_order is not None else item["sort_order"],
            "updated_at": _now(),
        }
        if data["job_type"] not in JOB_TYPES:
            raise HTTPException(400, "job_type must be remote or talent")
        if data["employment_type"] not in EMPLOYMENT_TYPES:
            raise HTTPException(400, "Invalid employment_type")

        conn.execute(
            """
            UPDATE jobs
            SET title = ?, job_type = ?, is_active = ?, location = ?, employment_type = ?, description = ?, sort_order = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                data["title"],
                data["job_type"],
                data["is_active"],
                data["location"],
                data["employment_type"],
                data["description"],
                data["sort_order"],
                data["updated_at"],
                job_id,
            ),
        )
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user.get("email") or "admin", "update", "job", f"Updated job #{job_id}", data["updated_at"]),
        )
        updated = one(conn, "SELECT * FROM jobs WHERE id = ?", (job_id,))
    return _normalize(updated)


@router.delete("/jobs/{job_id}")
def admin_delete_job(job_id: int, user=Depends(current_user)):
    with get_db() as conn:
        item = one(conn, "SELECT * FROM jobs WHERE id = ?", (job_id,))
        if not item:
            raise HTTPException(404, "Job not found")
        conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        conn.execute(
            "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (user.get("email") or "admin", "delete", "job", f"Deleted job #{job_id}: {item['title']}", _now()),
        )
    return {"ok": True}


@router.get("/public/jobs")
def public_list_jobs(
    job_type: str | None = Query(default=None),
    q: str | None = None,
):
    with get_db() as conn:
        counts_rows = rows(
            conn,
            "SELECT job_type, COUNT(*) AS c FROM jobs WHERE is_active = 1 GROUP BY job_type",
        )
        counts = {"remote": 0, "talent": 0}
        for row in counts_rows:
            if row["job_type"] in counts:
                counts[row["job_type"]] = row["c"]

        sql = "SELECT id, title, job_type, location, employment_type, description, sort_order, updated_at FROM jobs WHERE is_active = 1"
        params: list = []
        if job_type in JOB_TYPES:
            sql += " AND job_type = ?"
            params.append(job_type)
        if q and q.strip():
            sql += " AND (title LIKE ? OR location LIKE ? OR description LIKE ?)"
            like = f"%{q.strip()}%"
            params.extend([like, like, like])
        sql += " ORDER BY sort_order ASC, updated_at DESC, id DESC"
        items = [_normalize(item) for item in rows(conn, sql, tuple(params))]
    return {
        "items": items,
        "total": len(items),
        "counts": counts,
    }


@router.get("/public/jobs/{job_id}")
def public_get_job(job_id: int):
    with get_db() as conn:
        item = one(
            conn,
            """
            SELECT id, title, job_type, location, employment_type, description, sort_order, updated_at
            FROM jobs WHERE id = ? AND is_active = 1
            """,
            (job_id,),
        )
    if not item:
        raise HTTPException(404, "Job not found")
    return _normalize(item)

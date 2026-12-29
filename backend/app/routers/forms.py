import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from ..config import DATA_DIR
from ..database import get_db, one, rows
from ..security import current_user

router = APIRouter(prefix="/forms", tags=["forms"])

FORM_LABELS = {
    "hire": "Hire Remote Talent",
    "apply": "Apply for Jobs",
    "contact": "Contact",
    "partner": "Partner",
    "dispatch": "Dispatch",
    "home_service": "Home Service",
    "book_call": "Book a Call",
    "newsletter": "Newsletter",
}

APPLY_STATUSES = ("new", "screening", "interview", "hired", "rejected", "read")
HIRE_STATUSES = ("new", "shortlist", "interview", "placed", "declined", "read")
DEFAULT_STATUSES = ("new", "read")

PIPELINE_BY_TYPE = {
    "apply": APPLY_STATUSES,
    "hire": HIRE_STATUSES,
}


def allowed_statuses(form_type: str) -> tuple[str, ...]:
    return PIPELINE_BY_TYPE.get(form_type, DEFAULT_STATUSES)


class StatusBody(BaseModel):
    status: str


def strip_file_content(payload: dict) -> dict:
    """Drop inline base64 file bodies; lists only need the file name and size."""
    if not isinstance(payload, dict):
        return {}
    return {
        key: {k: v for k, v in value.items() if k != "content_base64"} if isinstance(value, dict) else value
        for key, value in payload.items()
    }


def _list_form_files(form_id: int) -> list[dict]:
    folder = DATA_DIR / "uploads" / "forms" / str(form_id)
    if not folder.is_dir():
        return []
    files = []
    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue
        stored = path.name
        key, _, name = stored.partition("__")
        if not name:
            key, name = "attachment", stored
        files.append(
            {
                "key": key,
                "name": name,
                "stored": stored,
                "size": path.stat().st_size,
                "path": path,
            }
        )
    return files


def _normalize_payload_files(payload: dict, files: list[dict]) -> dict:
    data = dict(payload or {})
    by_key = {item["key"]: item for item in files}

    for key, meta in by_key.items():
        current = data.get(key)
        name = meta["name"]
        if isinstance(current, str) and current.strip():
            name = current.strip()
        elif isinstance(current, dict) and (current.get("name") or current.get("filename")):
            name = current.get("name") or current.get("filename")

        entry = {
            "name": name,
            "size": meta["size"],
            "stored": meta["stored"],
        }
        # The file is on disk, so the client downloads it via /files/{stored}
        data[key] = entry

    # Drop non-serializable path refs from response files list later
    return data


def _parse(item: dict, with_files: bool = False) -> dict:
    item["form_label"] = FORM_LABELS.get(item["form_type"], item["form_type"])
    try:
        item["payload"] = json.loads(item["payload"])
    except (json.JSONDecodeError, TypeError):
        item["payload"] = {}
    if with_files:
        files = _list_form_files(item["id"])
        item["payload"] = _normalize_payload_files(item["payload"], files)
        item["files"] = [
            {"key": f["key"], "name": f["name"], "stored": f["stored"], "size": f["size"]}
            for f in files
        ]
    else:
        item["payload"] = strip_file_content(item["payload"])
    return item


@router.get("/counts")
def form_counts(_: dict = Depends(current_user)):
    """Lightweight unread counters for the sidebar, which polls this often."""
    with get_db() as conn:
        counts = {
            row["form_type"]: row
            for row in rows(
                conn,
                """SELECT form_type,
                          SUM(CASE WHEN status = 'new' THEN 1 ELSE 0 END) AS new_count,
                          COUNT(*) AS total
                   FROM form_submissions
                   GROUP BY form_type""",
            )
        }
    groups = []
    for key, label in FORM_LABELS.items():
        stats = counts.get(key) or {"new_count": 0, "total": 0}
        groups.append({"id": key, "label": label, "new": stats["new_count"] or 0, "total": stats["total"] or 0})
    return {
        "new": sum(row["new_count"] or 0 for row in counts.values()),
        "total": sum(row["total"] or 0 for row in counts.values()),
        "groups": groups,
    }


@router.get("")
def list_forms(
    form_type: str | None = None,
    status: str | None = None,
    q: str | None = None,
    job_id: str | None = None,
    _: dict = Depends(current_user),
):
    sql = """
        SELECT id, form_type, status, full_name, email, company, payload, created_at
        FROM form_submissions
        WHERE 1 = 1
    """
    params: list = []
    if form_type:
        sql += " AND form_type = ?"
        params.append(form_type)
    if status:
        sql += " AND status = ?"
        params.append(status)
    if q:
        sql += " AND (full_name LIKE ? OR email LIKE ? OR company LIKE ? OR payload LIKE ?)"
        like = f"%{q}%"
        params.extend([like, like, like, like])
    if job_id and str(job_id).strip():
        jid = str(job_id).strip()
        sql += """ AND (
            CAST(json_extract(payload, '$.jobId') AS TEXT) = ?
            OR CAST(json_extract(payload, '$.job_id') AS TEXT) = ?
        )"""
        params.extend([jid, jid])
    sql += """
        ORDER BY CASE WHEN status = 'new' THEN 0 ELSE 1 END,
                 datetime(created_at) DESC
    """

    with get_db() as conn:
        items = [_parse(item) for item in rows(conn, sql, tuple(params))]
        total = one(conn, "SELECT COUNT(*) AS c FROM form_submissions")["c"]
        new_count = one(conn, "SELECT COUNT(*) AS c FROM form_submissions WHERE status = 'new'")["c"]
        type_counts = rows(
            conn,
            """SELECT form_type,
                      SUM(CASE WHEN status = 'new' THEN 1 ELSE 0 END) AS new_count,
                      COUNT(*) AS total
               FROM form_submissions
               GROUP BY form_type""",
        )
        status_counts = {}
        if form_type:
            for row in rows(
                conn,
                "SELECT status, COUNT(*) AS c FROM form_submissions WHERE form_type = ? GROUP BY status",
                (form_type,),
            ):
                status_counts[row["status"]] = row["c"]

    counts_map = {row["form_type"]: row for row in type_counts}
    groups = []
    for key, label in FORM_LABELS.items():
        stats = counts_map.get(key) or {"new_count": 0, "total": 0}
        groups.append(
            {
                "id": key,
                "label": label,
                "new": stats["new_count"] or 0,
                "total": stats["total"] or 0,
            }
        )

    return {
        "items": items,
        "groups": groups,
        "total": total,
        "new": new_count,
        "status_counts": status_counts,
        "pipeline": list(allowed_statuses(form_type)) if form_type else [],
        "types": [{"id": k, "label": v} for k, v in FORM_LABELS.items()],
    }


@router.get("/{form_id}")
def get_form(form_id: int, _: dict = Depends(current_user)):
    with get_db() as conn:
        item = one(
            conn,
            "SELECT id, form_type, status, full_name, email, company, payload, created_at FROM form_submissions WHERE id = ?",
            (form_id,),
        )
    if not item:
        raise HTTPException(status_code=404, detail="Submission not found")
    return _parse(item, with_files=True)


@router.get("/{form_id}/files/{stored}")
def download_form_file(form_id: int, stored: str, _: dict = Depends(current_user)):
    if not stored or "/" in stored or "\\" in stored or ".." in stored:
        raise HTTPException(status_code=400, detail="Invalid file")
    with get_db() as conn:
        item = one(conn, "SELECT id FROM form_submissions WHERE id = ?", (form_id,))
    if not item:
        raise HTTPException(status_code=404, detail="Submission not found")
    path = (DATA_DIR / "uploads" / "forms" / str(form_id) / stored).resolve()
    root = (DATA_DIR / "uploads" / "forms" / str(form_id)).resolve()
    if root not in path.parents and path != root:
        raise HTTPException(status_code=400, detail="Invalid file")
    if not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    download_name = stored.split("__", 1)[-1] or stored
    return FileResponse(path, filename=download_name, media_type="application/octet-stream")


@router.patch("/{form_id}")
def patch_form(form_id: int, body: StatusBody, _: dict = Depends(current_user)):
    with get_db() as conn:
        item = one(conn, "SELECT id, form_type FROM form_submissions WHERE id = ?", (form_id,))
        if not item:
            raise HTTPException(status_code=404, detail="Submission not found")
        allowed = allowed_statuses(item["form_type"])
        if body.status not in allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status for {item['form_type']}. Allowed: {', '.join(allowed)}",
            )
        conn.execute("UPDATE form_submissions SET status = ? WHERE id = ?", (body.status, form_id))
    return {"ok": True, "status": body.status}

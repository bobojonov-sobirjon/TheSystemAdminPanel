"""
Calendar / bookings endpoint.
Returns all form_submissions (all types, or filtered by form_type),
plus per-day aggregates for the requested month.
"""
from datetime import datetime, timedelta, timezone
import json

from fastapi import APIRouter, Depends, Query

from ..database import get_db, one, rows
from ..security import current_user

router = APIRouter(prefix="/calendar", tags=["calendar"])

FORM_LABELS = {
    "hire": "Hiring Request",
    "apply": "Application",
    "contact": "Contact",
    "partner": "Partner Inquiry",
    "dispatch": "Dispatch",
    "home_service": "Home Service",
    "book_call": "Book a Call",
    "newsletter": "Newsletter",
}

STATUS_LABELS = {
    "new": "Pending",
    "read": "Reviewed",
}


def _parse_payload(raw):
    try:
        return json.loads(raw or "{}")
    except Exception:
        return {}


def _submission_to_event(row):
    payload = _parse_payload(row["payload"])
    return {
        "id": row["id"],
        "form_type": row["form_type"],
        "label": FORM_LABELS.get(row["form_type"], row["form_type"]),
        "status": row["status"],
        "status_label": STATUS_LABELS.get(row["status"], row["status"].title()),
        "full_name": row["full_name"] or payload.get("name") or payload.get("fullName") or "",
        "email": row["email"] or payload.get("email") or payload.get("workEmail") or "",
        "company": row["company"] or payload.get("company") or payload.get("companyName") or "",
        "phone": payload.get("phone") or "",
        "topic": payload.get("discussion") or payload.get("topic") or payload.get("subject") or "",
        "time_zone": payload.get("timeZone") or payload.get("timezone") or payload.get("countryTimezone") or "",
        "source": payload.get("page_url") or "",
        "created_at": row["created_at"],
        # Day key for calendar grouping
        "day": str(row["created_at"] or "")[:10],
    }


@router.get("")
def calendar(
    year: int = Query(None),
    month: int = Query(None),
    form_type: str | None = Query(None),
    status: str | None = Query(None),
    _: dict = Depends(current_user),
):
    now = datetime.now(timezone.utc)
    y = year or now.year
    m = month or now.month

    # month start/end
    month_start = datetime(y, m, 1, tzinfo=timezone.utc)
    if m == 12:
        month_end = datetime(y + 1, 1, 1, tzinfo=timezone.utc)
    else:
        month_end = datetime(y, m + 1, 1, tzinfo=timezone.utc)

    start_iso = month_start.strftime("%Y-%m-%d")
    end_iso = month_end.strftime("%Y-%m-%d")

    sql = """
        SELECT id, form_type, status, full_name, email, company, payload, created_at
        FROM form_submissions
        WHERE substr(created_at,1,10) >= ? AND substr(created_at,1,10) < ?
    """
    params: list = [start_iso, end_iso]

    if form_type:
        sql += " AND form_type = ?"
        params.append(form_type)
    if status:
        sql += " AND status = ?"
        params.append(status)

    sql += " ORDER BY datetime(created_at) DESC"

    # Also get all-time stats for metrics
    with get_db() as conn:
        month_items = rows(conn, sql, tuple(params))
        events = [_submission_to_event(r) for r in month_items]

        # Total (not filtered by month) for metrics
        total_all = one(conn, "SELECT COUNT(*) AS c FROM form_submissions")["c"]
        total_new = one(conn, "SELECT COUNT(*) AS c FROM form_submissions WHERE status='new'")["c"]
        total_read = one(conn, "SELECT COUNT(*) AS c FROM form_submissions WHERE status='read'")["c"]

        # This month counts
        month_total = one(
            conn,
            "SELECT COUNT(*) AS c FROM form_submissions WHERE substr(created_at,1,10)>=? AND substr(created_at,1,10)<?",
            (start_iso, end_iso),
        )["c"]
        month_new = one(
            conn,
            "SELECT COUNT(*) AS c FROM form_submissions WHERE status='new' AND substr(created_at,1,10)>=? AND substr(created_at,1,10)<?",
            (start_iso, end_iso),
        )["c"]

        # Per-day breakdown for this month
        day_rows = rows(
            conn,
            """SELECT substr(created_at,1,10) AS day, COUNT(*) AS c
               FROM form_submissions
               WHERE substr(created_at,1,10)>=? AND substr(created_at,1,10)<?
               GROUP BY day""",
            (start_iso, end_iso),
        )
        days_map = {r["day"]: r["c"] for r in day_rows}

        # Build full month grid
        days_in_month = (month_end - month_start).days
        month_grid = []
        for i in range(days_in_month):
            d = (month_start + timedelta(days=i)).strftime("%Y-%m-%d")
            month_grid.append({"day": d, "count": days_map.get(d, 0)})

        # Form type breakdown
        type_rows = rows(
            conn,
            "SELECT form_type, COUNT(*) AS c FROM form_submissions GROUP BY form_type ORDER BY c DESC",
        )

        # Recent 15 events across all time for sidebar
        recent = rows(
            conn,
            """SELECT id, form_type, status, full_name, email, company, payload, created_at
               FROM form_submissions ORDER BY datetime(created_at) DESC LIMIT 15""",
        )
        recent_events = [_submission_to_event(r) for r in recent]

    return {
        "year": y,
        "month": m,
        "events": events,
        "month_grid": month_grid,
        "recent_events": recent_events,
        "metrics": {
            "total": total_all,
            "new": total_new,
            "read": total_read,
            "month_total": month_total,
            "month_new": month_new,
        },
        "by_type": [
            {"form_type": r["form_type"], "label": FORM_LABELS.get(r["form_type"], r["form_type"]), "count": r["c"]}
            for r in type_rows
        ],
        "form_types": [{"id": k, "label": v} for k, v in FORM_LABELS.items()],
    }

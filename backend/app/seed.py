from datetime import datetime, timezone
import secrets

from .config import DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_PASSWORD
from .content_seed import PAGES
from .database import get_db, one, rows
from .security import hash_password


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def seed_if_empty() -> None:
    with get_db() as conn:
        existing = one(conn, "SELECT COUNT(*) AS c FROM users")
        if existing and existing["c"]:
            return
        _seed_all(conn)


def migrate_locales() -> None:
    with get_db() as conn:
        conn.execute("DELETE FROM translations WHERE locale = 'uz'")
        conn.execute("DELETE FROM locales WHERE code = 'uz'")
        conn.execute(
            """INSERT OR IGNORE INTO locales (code, label, short_label, is_default, is_enabled, sort_order)
               VALUES ('en', 'English', 'EN', 1, 1, 1)"""
        )
        conn.execute(
            """INSERT OR IGNORE INTO locales (code, label, short_label, is_default, is_enabled, sort_order)
               VALUES ('ru', 'Русский', 'RU', 0, 1, 2)"""
        )
        conn.execute("UPDATE locales SET is_default = 0, is_enabled = 1")
        conn.execute(
            "UPDATE locales SET is_default = 1, is_enabled = 1, sort_order = 1 WHERE code = 'en'"
        )
        conn.execute(
            "UPDATE locales SET is_default = 0, is_enabled = 1, sort_order = 2 WHERE code = 'ru'"
        )
        conn.execute("UPDATE settings SET value = 'en' WHERE key = 'default_locale'")
        conn.execute("UPDATE settings SET value = 'en' WHERE key = 'fallback_locale'")
        missing_ru = one(
            conn,
            """
            SELECT COUNT(*) AS c FROM content_fields cf
            WHERE NOT EXISTS (
              SELECT 1 FROM translations t WHERE t.field_id = cf.id AND t.locale = 'ru'
            )
            """,
        )
        if missing_ru and missing_ru["c"]:
            ts = now_iso()
            conn.execute(
                """
                INSERT INTO translations (field_id, locale, draft_value, published_value, updated_at)
                SELECT id, 'ru', '', '', ? FROM content_fields
                WHERE id NOT IN (SELECT field_id FROM translations WHERE locale = 'ru')
                """,
                (ts,),
            )


DEMO_FORM_EMAILS = (
    "daniel@northline.io",
    "amelia@brightops.co",
    "malika.k@gmail.com",
    "samir.y@gmail.com",
    "james@acrehome.com",
    "hello@nodira.academy",
    "ops@omarfreight.com",
    "laylo@homesync.io",
    "kevin@hartwell.group",
    "zarina.t@gmail.com",
    "test@apply.com",
)


def migrate_forms() -> None:
    with get_db() as conn:
        conn.execute(
            "UPDATE form_submissions SET status = 'read' WHERE status IN ('seen', 'replied', 'archived')"
        )
        purged = one(conn, "SELECT value FROM settings WHERE key = 'demo_forms_purged'")
        if not purged or purged["value"] != "1":
            placeholders = ",".join("?" for _ in DEMO_FORM_EMAILS)
            conn.execute(
                f"DELETE FROM form_submissions WHERE lower(email) IN ({placeholders})",
                tuple(email.lower() for email in DEMO_FORM_EMAILS),
            )
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('demo_forms_purged', '1')")


def migrate_chat() -> None:
    with get_db() as conn:
        cols = [row["name"] for row in conn.execute("PRAGMA table_info(chat_conversations)").fetchall()]
        adds = {
            "visitor_token": "visitor_token TEXT",
            "page_url": "page_url TEXT NOT NULL DEFAULT ''",
            "locale": "locale TEXT NOT NULL DEFAULT 'en'",
            "last_seen": "last_seen TEXT",
            "chat_phase": "chat_phase TEXT NOT NULL DEFAULT 'bot'",
            "tree_node": "tree_node TEXT NOT NULL DEFAULT ''",
            "admin_last_read_id": "admin_last_read_id INTEGER NOT NULL DEFAULT 0",
        }
        for name, ddl in adds.items():
            if name not in cols:
                conn.execute(f"ALTER TABLE chat_conversations ADD COLUMN {ddl}")
        empty = rows(conn, "SELECT id FROM chat_conversations WHERE visitor_token IS NULL OR visitor_token = ''")
        for item in empty:
            token = f"guest-{item['id']:04d}-{secrets.token_hex(3)}"
            conn.execute(
                "UPDATE chat_conversations SET visitor_token = ?, visitor_name = COALESCE(NULLIF(visitor_name,''), ?) WHERE id = ?",
                (token, f"Guest {item['id']}", item["id"]),
            )
        msg_cols = [row["name"] for row in conn.execute("PRAGMA table_info(chat_messages)").fetchall()]
        if "meta" not in msg_cols:
            conn.execute("ALTER TABLE chat_messages ADD COLUMN meta TEXT NOT NULL DEFAULT ''")
        conn.execute(
            """UPDATE chat_conversations SET chat_phase = 'live'
               WHERE id IN (SELECT DISTINCT conversation_id FROM chat_messages WHERE sender = 'operator')"""
        )
        purged = one(conn, "SELECT value FROM settings WHERE key = 'demo_chats_purged'")
        if not purged or purged["value"] != "1":
            conn.execute("DELETE FROM chat_messages")
            conn.execute("DELETE FROM chat_conversations")
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('demo_chats_purged', '1')")



def _seed_all(conn) -> None:
    ts = now_iso()

    conn.execute(
        "INSERT INTO users (email, password_hash, full_name, role, created_at) VALUES (?, ?, ?, ?, ?)",
        (DEFAULT_ADMIN_EMAIL, hash_password(DEFAULT_ADMIN_PASSWORD), DEFAULT_ADMIN_NAME, "admin", ts),
    )

    locales = [
        ("en", "English", "EN", 1, 1, 1),
        ("ru", "Русский", "RU", 0, 1, 2),
    ]
    conn.executemany(
        "INSERT INTO locales (code, label, short_label, is_default, is_enabled, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
        locales,
    )

    conn.executemany(
        "INSERT INTO settings (key, value) VALUES (?, ?)",
        [
            ("site_name", "THE SYSTEM"),
            ("default_locale", "en"),
            ("fallback_locale", "en"),
        ],
    )

    for page in PAGES:
        cur = conn.execute(
            "INSERT INTO pages (slug, path, group_key, title, sort_order) VALUES (?, ?, ?, ?, ?)",
            (page["slug"], page["path"], page["group"], page["title"], page["sort"]),
        )
        page_id = cur.lastrowid
        for si, section in enumerate(page["sections"]):
            scur = conn.execute(
                "INSERT INTO sections (page_id, key, title, kind, sort_order) VALUES (?, ?, ?, ?, ?)",
                (page_id, section["key"], section["title"], section["kind"], si),
            )
            section_id = scur.lastrowid
            for fi, field in enumerate(section["fields"]):
                fcur = conn.execute(
                    "INSERT INTO content_fields (section_id, field_key, label, field_type, sort_order) VALUES (?, ?, ?, ?, ?)",
                    (section_id, field["key"], field["label"], field["type"], fi),
                )
                field_id = fcur.lastrowid
                en = field.get("en") or ""
                conn.execute(
                    "INSERT INTO translations (field_id, locale, draft_value, published_value, updated_at) VALUES (?, 'en', ?, ?, ?)",
                    (field_id, en, en, ts),
                )
                conn.execute(
                    "INSERT INTO translations (field_id, locale, draft_value, published_value, updated_at) VALUES (?, 'ru', '', '', ?)",
                    (field_id, ts),
                )

    conn.execute(
        "INSERT INTO activity_log (actor, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
        ("system", "seed", "workspace", "Admin workspace initialized with site content", ts),
    )


COPY_FIXES = [
    (
        "remote-career-paths",
        "hero",
        "subtitle",
        "Explore career directions and role tracks for global remote work.",
        "Discover role tracks designed for remote work—from customer support to operations—and find the path that matches your strengths and goals.",
    ),
    (
        "remote-career-paths",
        "hero",
        "btn_primary",
        "Apply for Remote Jobs",
        "Apply as a Candidate",
    ),
    (
        "remote-career-paths",
        "cta",
        "btn_primary",
        "Apply now",
        "Apply as a Candidate",
    ),
    (
        "roles-industries",
        "hero",
        "subtitle",
        "Supported roles across sectors — from operations to specialist functions.",
        "The right talent for every function. The right fit for every industry.",
    ),
    (
        "hiring-process",
        "faq",
        "faq_0_q",
        "How fast can we start?",
        "How long does the hiring process take?",
    ),
    (
        "hiring-process",
        "faq",
        "faq_0_a",
        "Most teams receive a shortlist within 48–72 hours after the intake call.",
        "Most roles move from request to hire in 7–14 days, depending on role complexity and interview availability.",
    ),
    (
        "hiring-process",
        "faq",
        "faq_1_q",
        "Can we hire for multiple roles?",
        "How do you ensure candidate quality?",
    ),
    (
        "hiring-process",
        "faq",
        "faq_1_a",
        "Yes. We support single hires and multi-role team builds in parallel.",
        "Every professional passes multi-stage screening: skills assessment, English evaluation, interviews, and reference checks.",
    ),
    (
        "hiring-process",
        "faq",
        "faq_2_q",
        "What if a hire is not the right fit?",
        "Can I interview candidates before hiring?",
    ),
    (
        "hiring-process",
        "faq",
        "faq_2_a",
        "Replacement support is included in the first 30 days.",
        "Yes. You only meet shortlisted, pre-vetted candidates—and you make the final hiring decision.",
    ),
    (
        "home",
        "hero_cards",
        "item_2_title",
        "Global Talent from Uzbekistan",
        "Global Talent from",
    ),
]


def migrate_content_seed() -> None:
    ts = now_iso()
    with get_db() as conn:
        locales = [row["code"] for row in rows(conn, "SELECT code FROM locales")]
        if "en" not in locales:
            locales.append("en")
        for page in PAGES:
            existing_page = one(conn, "SELECT id FROM pages WHERE slug = ?", (page["slug"],))
            if not existing_page:
                continue
            page_id = existing_page["id"]
            for si, section in enumerate(page["sections"]):
                existing_section = one(
                    conn,
                    "SELECT id FROM sections WHERE page_id = ? AND key = ?",
                    (page_id, section["key"]),
                )
                if existing_section:
                    section_id = existing_section["id"]
                else:
                    cur = conn.execute(
                        "INSERT INTO sections (page_id, key, title, kind, sort_order) VALUES (?, ?, ?, ?, ?)",
                        (page_id, section["key"], section["title"], section["kind"], si),
                    )
                    section_id = cur.lastrowid
                for fi, field in enumerate(section["fields"]):
                    existing_field = one(
                        conn,
                        "SELECT id FROM content_fields WHERE section_id = ? AND field_key = ?",
                        (section_id, field["key"]),
                    )
                    if existing_field:
                        continue
                    cur = conn.execute(
                        """INSERT INTO content_fields (section_id, field_key, label, field_type, sort_order)
                           VALUES (?, ?, ?, ?, ?)""",
                        (section_id, field["key"], field["label"], field["type"], fi),
                    )
                    field_id = cur.lastrowid
                    english = field.get("en") or ""
                    for code in locales:
                        draft = english if code == "en" else ""
                        published = english if code == "en" else ""
                        conn.execute(
                            """INSERT OR IGNORE INTO translations
                               (field_id, locale, draft_value, published_value, updated_at)
                               VALUES (?, ?, ?, ?, ?)""",
                            (field_id, code, draft, published, ts),
                        )
        for slug, section_key, field_key, old, new in COPY_FIXES:
            conn.execute(
                """
                UPDATE translations
                SET draft_value = ?, published_value = CASE
                    WHEN published_value = ? THEN ?
                    ELSE published_value
                END, updated_at = ?
                WHERE draft_value = ?
                  AND field_id IN (
                    SELECT cf.id FROM content_fields cf
                    JOIN sections s ON s.id = cf.section_id
                    JOIN pages p ON p.id = s.page_id
                    WHERE p.slug = ? AND s.key = ? AND cf.field_key = ?
                  )
                """,
                (new, old, new, ts, old, slug, section_key, field_key),
            )


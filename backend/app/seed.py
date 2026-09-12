from datetime import datetime, timezone
import json
import secrets
import shutil
from pathlib import Path

from .config import DATA_DIR, DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_PASSWORD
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


def migrate_jobs() -> None:
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              title TEXT NOT NULL,
              job_type TEXT NOT NULL,
              is_active INTEGER NOT NULL DEFAULT 1,
              location TEXT NOT NULL DEFAULT 'Remote',
              employment_type TEXT NOT NULL DEFAULT 'full-time',
              description TEXT NOT NULL DEFAULT '',
              sort_order INTEGER NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            )
            """
        )
        count = one(conn, "SELECT COUNT(*) AS c FROM jobs")
        if count and count["c"]:
            return
        ts = now_iso()
        samples = [
            (
                "Customer Support Specialist",
                "remote",
                1,
                "Remote · Uzbekistan",
                "full-time",
                "Help global customers over chat and email. Clear English, calm problem-solving, and CRM comfort required.",
                10,
            ),
            (
                "Virtual Assistant",
                "remote",
                1,
                "Remote · Worldwide",
                "part-time",
                "Own calendars, inbox triage, and light research for busy founders. Strong written communication is a must.",
                20,
            ),
            (
                "Dispatch Coordinator",
                "remote",
                1,
                "Remote · Time-zone overlap",
                "full-time",
                "Coordinate field teams, routes, and same-day updates. Ideal for candidates who stay organized under pressure.",
                30,
            ),
            (
                "Remote Sales Support",
                "talent",
                1,
                "Remote · US overlap",
                "contract",
                "Businesses looking for SDR / sales-support talent. Pre-vetted communicators ready for outreach and follow-up.",
                40,
            ),
            (
                "Ops & CRM Specialist",
                "talent",
                1,
                "Remote · EU / US",
                "full-time",
                "Hire organized operators who keep CRM pipelines clean, tickets moving, and reporting accurate.",
                50,
            ),
            (
                "Finance Support Associate",
                "talent",
                0,
                "Remote",
                "part-time",
                "Inactive sample role for bookkeeping and invoice support. Toggle active when ready to publish.",
                60,
            ),
        ]
        for title, job_type, is_active, location, employment_type, description, sort_order in samples:
            conn.execute(
                """
                INSERT INTO jobs (title, job_type, is_active, location, employment_type, description, sort_order, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (title, job_type, is_active, location, employment_type, description, sort_order, ts, ts),
            )


def migrate_success_stories() -> None:
    upload_root = DATA_DIR / "uploads" / "stories"
    upload_root.mkdir(parents=True, exist_ok=True)
    site_stories = Path(__file__).resolve().parents[3] / "TheSystemSite" / "src" / "assets" / "stories"

    def ensure_image(slug: str) -> str:
        dest = upload_root / f"{slug}.jpg"
        if not dest.exists() and site_stories.is_dir():
            src = site_stories / f"{slug}.jpg"
            if src.exists():
                shutil.copy2(src, dest)
        if dest.exists():
            return f"/api/public/media/stories/{slug}.jpg"
        return ""

    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS success_stories (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              slug TEXT UNIQUE NOT NULL,
              title TEXT NOT NULL,
              category TEXT NOT NULL,
              audience TEXT NOT NULL,
              summary TEXT NOT NULL DEFAULT '',
              body TEXT NOT NULL DEFAULT '',
              name TEXT NOT NULL DEFAULT '',
              role TEXT NOT NULL DEFAULT '',
              quote TEXT NOT NULL DEFAULT '',
              image_url TEXT NOT NULL DEFAULT '',
              hired_weeks INTEGER NOT NULL DEFAULT 4,
              trained_weeks INTEGER NOT NULL DEFAULT 4,
              remote INTEGER NOT NULL DEFAULT 1,
              skills TEXT NOT NULL DEFAULT '[]',
              story_date TEXT NOT NULL DEFAULT '',
              impact INTEGER NOT NULL DEFAULT 80,
              is_featured INTEGER NOT NULL DEFAULT 0,
              is_active INTEGER NOT NULL DEFAULT 1,
              sort_order INTEGER NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            )
            """
        )
        count = one(conn, "SELECT COUNT(*) AS c FROM success_stories")
        if count and count["c"]:
            return

        ts = now_iso()
        samples = [
            ("neha", True, "Placement Stories", "For Professionals", "From Aspiring Assistant to Executive Assistant",
             "Neha joined THE SYSTEM with no prior remote experience. After training, she secured a remote Executive Assistant role.",
             "Neha joined THE SYSTEM looking for a clearer remote career path. After focused training in executive support workflows, calendar ownership, and professional communication, she was matched with a growing company that needed reliable remote coordination.",
             "Neha P.", "Executive Assistant", "THE SYSTEM matched me with the perfect role and prepared me for remote success.",
             4, 8, ["Executive Support", "Calendar Management", "Inbox Management", "Client Communication"], "2025-11-12", 96, 10),
            ("aisha", False, "Placement Stories", "For Professionals", "Virtual Bookkeeper Hired in 5 Weeks",
             "A focused skills path led to a remote bookkeeping placement with strong weekly routines.",
             "Aisha completed practical finance workflows and remote collaboration training, then moved into a virtual bookkeeping role supporting a distributed team.",
             "Aisha M.", "Virtual Bookkeeper", "I finally had a clear path from learning to paid remote work.",
             5, 6, ["Bookkeeping", "Excel", "Client Communication"], "2025-10-02", 88, 20),
            ("samir", False, "Hiring Success", "For Businesses", "Operations Hire That Scaled Support Capacity",
             "A SaaS team filled a remote ops seat quickly with a ready-to-contribute professional.",
             "The hiring team needed dependable remote operations support. THE SYSTEM aligned role requirements, shortlisted ready candidates, and helped complete onboarding with clarity.",
             "Samir T.", "Operations Associate", "The match was accurate and the first month felt productive immediately.",
             3, 5, ["Operations", "CRM", "Process Tracking"], "2025-09-18", 92, 30),
            ("laylo", False, "Career Growth", "For Professionals", "From Training Graduate to Team Lead Track",
             "Career Lab coaching helped Laylo grow beyond her first remote placement.",
             "After placement, Laylo continued with Career Lab coaching, improved stakeholder communication, and moved toward leadership responsibilities.",
             "Laylo S.", "Support Specialist", "Growth did not stop at hiring — support continued as my role expanded.",
             6, 7, ["Support", "Coaching", "Leadership Basics"], "2025-08-21", 90, 40),
            ("daniel", False, "Business Impact", "For Businesses", "Customer Success Coverage Across Time Zones",
             "A business expanded coverage without sacrificing response quality.",
             "With THE SYSTEM talent, the company added reliable CS coverage and improved first-response consistency for global customers.",
             "Daniel W.", "Customer Success Manager", "We gained coverage and quality at the same time.",
             4, 4, ["Customer Success", "CRM", "English Communication"], "2025-07-30", 94, 50),
            ("malika", False, "Placement Stories", "For Professionals", "Remote Sales Support Role in 4 Weeks",
             "Malika used communication training to step into a sales support seat.",
             "Through Academy practice and interview prep, Malika presented confidently and secured a remote sales support role aligned with her strengths.",
             "Malika N.", "Sales Support Associate", "Interview prep made me feel ready instead of guessing.",
             4, 5, ["Sales Support", "CRM", "Writing"], "2025-07-08", 86, 60),
            ("james", False, "Hiring Success", "For Businesses", "Executive Support Matched in One Screening Cycle",
             "A founder found reliable calendar and communication support remotely.",
             "After one screening cycle, the founder hired a remote executive support professional prepared for async collaboration and priority management.",
             "James C.", "Founder, Growth Studio", "It felt like hiring someone already familiar with remote standards.",
             2, 6, ["Executive Support", "Scheduling", "Documentation"], "2025-06-14", 91, 70),
            ("zarina", False, "Career Growth", "For Professionals", "From First Remote Job to Stronger Portfolio",
             "Zarina built proof of work and moved into higher-responsibility tasks.",
             "Ongoing mentoring helped Zarina document outcomes, improve delivery habits, and earn broader ownership in her remote role.",
             "Zarina A.", "Admin Coordinator", "I learned how to show impact, not just complete tasks.",
             5, 8, ["Admin", "Reporting", "Process"], "2025-05-22", 84, 80),
            ("omar", False, "Business Impact", "For Businesses", "Faster Onboarding Reduced Manager Overhead",
             "Structured preparation shortened the first 30 days for a new hire.",
             "Because candidates arrived with remote readiness training, managers spent less time on basics and more on role-specific coaching.",
             "Omar H.", "Team Manager", "Onboarding felt lighter and outcomes showed up earlier.",
             3, 5, ["Onboarding", "Operations", "Training"], "2025-04-19", 89, 90),
            ("nodira", False, "Placement Stories", "For Professionals", "CRM Coordinator Placed After Career Lab",
             "Hands-on CRM practice translated directly into a placement-ready profile.",
             "Nodira practiced CRM workflows in Academy and Career Lab, then matched into a coordinator role supporting pipeline hygiene and follow-ups.",
             "Nodira B.", "CRM Coordinator", "Practice made the interview feel familiar.",
             6, 7, ["CRM", "Data Entry", "Follow-ups"], "2025-03-28", 87, 100),
            ("kevin", False, "Hiring Success", "For Businesses", "Reliable Remote Admin Support in Peak Season",
             "A seasonal workload was handled without lowering quality standards.",
             "THE SYSTEM helped fill a temporary surge with a remote-ready admin professional who maintained quality under volume.",
             "Kevin P.", "Ops Director", "We got capacity without chaos.",
             2, 4, ["Admin Support", "Inbox", "Prioritization"], "2025-03-02", 85, 110),
            ("sevara", False, "Career Growth", "For Professionals", "Communication Skills Unlocked Better Opportunities",
             "Stronger writing and speaking opened higher-fit remote roles.",
             "Sevara improved business communication through Academy modules and moved from general applications into stronger, better-aligned interviews.",
             "Sevara D.", "Client Communications Associate", "Clear communication changed my opportunities.",
             5, 6, ["Writing", "Client Comms", "English"], "2025-02-11", 83, 120),
        ]

        for (
            slug, featured, category, audience, title, summary, body, name, role, quote,
            hired, trained, skills, story_date, impact, sort_order,
        ) in samples:
            conn.execute(
                """
                INSERT INTO success_stories (
                  slug, title, category, audience, summary, body, name, role, quote, image_url,
                  hired_weeks, trained_weeks, remote, skills, story_date, impact,
                  is_featured, is_active, sort_order, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, 1, ?, ?, ?)
                """,
                (
                    slug, title, category, audience, summary, body, name, role, quote, ensure_image(slug),
                    hired, trained, json.dumps(skills), story_date, impact,
                    1 if featured else 0, sort_order, ts, ts,
                ),
            )


import asyncio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from .chat_hub import hub
from .config import CORS_ORIGINS
from .database import init_db
from .routers import auth, calendar, chat, content, dashboard, forms, jobs, locales, pages, public_chat, public_content, public_forms, reports, settings, success_stories
from .seed import migrate_chat, migrate_content_seed, migrate_forms, migrate_jobs, migrate_locales, migrate_success_stories, seed_if_empty

app = FastAPI(title="THE SYSTEM Admin API", version="1.0.0")

app.add_middleware(GZipMiddleware, minimum_size=1024, compresslevel=5)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(pages.router, prefix="/api")
app.include_router(content.router, prefix="/api")
app.include_router(locales.router, prefix="/api")
app.include_router(forms.router, prefix="/api")
app.include_router(public_forms.router, prefix="/api")
app.include_router(public_content.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(public_chat.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(calendar.router, prefix="/api")
app.include_router(jobs.router, prefix="/api")
app.include_router(success_stories.router, prefix="/api")
app.include_router(settings.router, prefix="/api")


@app.on_event("startup")
async def startup() -> None:
    init_db()
    seed_if_empty()
    migrate_locales()
    migrate_content_seed()
    migrate_chat()
    migrate_forms()
    migrate_jobs()
    migrate_success_stories()
    hub.bind_loop(asyncio.get_running_loop())
    asyncio.create_task(_stale_chat_loop())


async def _stale_chat_loop() -> None:
    """Periodically close chat rooms with no messages for 48 hours."""
    from .chat_status import close_stale_conversations
    from .database import get_db

    while True:
        try:
            with get_db() as conn:
                close_stale_conversations(conn)
        except Exception:
            pass
        await asyncio.sleep(3600)


@app.get("/api/health")
def health():
    return {"ok": True, "service": "the-system-admin"}

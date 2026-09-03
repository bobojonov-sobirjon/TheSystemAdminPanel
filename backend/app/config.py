from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "admin.db"

JWT_SECRET = "the-system-admin-dev-secret-change-in-production"
JWT_ALG = "HS256"
JWT_HOURS = 24 * 7

CORS_ORIGINS = [
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5175",
    "http://127.0.0.1:5175",
]

DEFAULT_ADMIN_EMAIL = "admin@thesystem.llc"
DEFAULT_ADMIN_PASSWORD = "Admin12345!"
DEFAULT_ADMIN_NAME = "System Admin"

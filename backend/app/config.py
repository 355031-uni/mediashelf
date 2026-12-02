import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    APP_USER_AGENT = os.getenv("APP_USER_AGENT", "MediaShelf/0.1 (contatto non configurato)")
    TMDB_READ_TOKEN = os.getenv("TMDB_READ_TOKEN")
    MEDIA_CACHE_DAYS = int(os.getenv("MEDIA_CACHE_DAYS", "30"))
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///mediashelf.db")

    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
    OAUTH_REDIRECT_URI = os.getenv(
        "OAUTH_REDIRECT_URI", "http://localhost:5173/api/auth/google/callback"
    )

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
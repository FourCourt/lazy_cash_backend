import os
from dotenv import load_dotenv
load_dotenv()

def _to_bool(s: str | None, default: bool = False) -> bool:
    if s is None:
        return default
    return s.strip().lower() in {"1", "true", "yes", "y", "on"}

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./app.db")

    # 簽章祕密與 Cookie
    APP_SECRET: bytes = os.getenv("APP_SECRET", "dev-secret-change-me").encode("utf-8")
    COOKIE_NAME: str = os.getenv("COOKIE_NAME", "lc_session")
    COOKIE_DOMAIN: str | None = os.getenv("COOKIE_DOMAIN") or None
    COOKIE_SECURE: bool = _to_bool(os.getenv("COOKIE_SECURE"), False)
    COOKIE_SAMESITE: str = os.getenv("COOKIE_SAMESITE", "lax")  # lax / strict / none
    SESSION_TTL_DAYS: int = int(os.getenv("SESSION_TTL_DAYS", "7"))

    # 登入安全策略
    FAILED_LOGIN_LOCK_THRESHOLD: int = int(os.getenv("FAILED_LOGIN_LOCK_THRESHOLD", "5"))

    # 忘記密碼
    RESET_TOKEN_TTL_MINUTES: int = int(os.getenv("RESET_TOKEN_TTL_MINUTES", os.getenv("RESET_TOKEN_TTL_MIN") or "30"))
    EXPOSE_RESET_TOKEN_IN_RESPONSE: bool = _to_bool(os.getenv("EXPOSE_RESET_TOKEN_IN_RESPONSE", "false"))
    RESET_LINK_BASE: str = os.getenv("RESET_LINK_BASE", "")  # 例如 https://front.example.com/reset-password

    # SMTP 寄信
    SMTP_HOST: str | None = os.getenv("SMTP_HOST") or None
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str | None = os.getenv("SMTP_USER") or None
    SMTP_PASSWORD: str | None = os.getenv("SMTP_PASSWORD") or None
    SMTP_FROM: str | None = os.getenv("SMTP_FROM") or None
    SMTP_TLS: bool = _to_bool(os.getenv("SMTP_TLS"), True)   # 預設 STARTTLS


settings = Settings()

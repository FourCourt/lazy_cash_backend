import os
import hmac
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Tuple, Optional

from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.config import settings
from app.models.user import User, UserSession

def _now_utc() -> datetime:
    return datetime.utcnow().replace(tzinfo=None)

def _sign(user_id: int, session_id: str) -> str:
    # HMAC-SHA256(user_id.session_id)
    msg = f"{user_id}.{session_id}".encode("utf-8")
    return hmac.new(settings.APP_SECRET, msg, hashlib.sha256).hexdigest()

def _new_session_id() -> str:
    # 32 bytes -> 64 hex chars
    return os.urandom(32).hex()

def build_token(user_id: int, session_id: str, signature: str) -> str:
    # token 三段式：userId.sessionId.sig
    return f"{user_id}.{session_id}.{signature}"

def parse_token(token: str) -> Optional[Tuple[int, str, str]]:
    try:
        user_id_str, session_id, sig = token.split(".", 2)
        user_id = int(user_id_str)
        if len(session_id) != 64 or len(sig) != 64:
            return None
        int(sig, 16)  # basic hex check
        int(session_id, 16)
        return user_id, session_id, sig
    except Exception:
        return None

def create_session(db: Session, user_id: int, ip_bytes: bytes | None, user_agent: str | None) -> str:
    session_id = _new_session_id()
    sig = _sign(user_id, session_id)

    rec = UserSession(
        user_id=user_id,
        session_id=session_id,
        token_signature=sig,
        ip=ip_bytes,
        user_agent=(user_agent or "")[:255],
        created_at=_now_utc(),
        last_seen_at=_now_utc(),
        revoked_at=None,
    )
    db.add(rec)
    # 不在這裡 commit，由呼叫端決定
    return build_token(user_id, session_id, sig)

def verify_session_token(db: Session, token: str) -> Optional[Tuple[User, UserSession]]:
    parsed = parse_token(token)
    if not parsed:
        return None
    user_id, session_id, sig = parsed

    # 先驗簽
    expected = _sign(user_id, session_id)
    if not hmac.compare_digest(sig, expected):
        return None

    # 查 DB
    rec = db.execute(
        select(UserSession).where(UserSession.session_id == session_id)
    ).scalar_one_or_none()
    if not rec or rec.revoked_at is not None or rec.user_id != user_id:
        return None

    user = db.execute(
        select(User).where(User.id == user_id)
    ).scalar_one_or_none()

    if not user:
        return None

    # 更新 last_seen（非必要，可註解）
    rec.last_seen_at = _now_utc()
    db.flush()

    return user, rec

import os
import hashlib
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import select, update

from app.repositories.user_repository import UserRepository
from app.models.user import User, UserLoginEvent, UserSession, PasswordReset
from app.schemas.user import RegisterIn
from app.schemas.auth import LoginIn, ForgotPasswordIn, ResetPasswordIn
from app.core import security
from app.core.config import settings
from app.core.session import create_session
from app.schemas.auth import ChangePasswordIn

class AuthService:
    def __init__(self, db: Session):
        self.db = db

    # ---------- Register ----------
    def register(self, data: RegisterIn) -> User:
        if UserRepository.get_by_username(self.db, data.username):
            raise ValueError("USERNAME_TAKEN")
        if data.email and UserRepository.get_by_email(self.db, data.email):
            raise ValueError("EMAIL_TAKEN")
        if data.phone and UserRepository.get_by_phone(self.db, data.phone):
            raise ValueError("PHONE_TAKEN")
        user = UserRepository.create(self.db, data.username, data.password, data.email, data.phone)
        return user

    # ---------- Login ----------
    def login(self, data: LoginIn, ip_str: str | None, user_agent: str | None) -> tuple[User, str]:
        user = UserRepository.find_for_login(self.db, data.identifier)
        if not user:
            self._log_event(None, succeeded=False, reason=4, ip_str=ip_str, user_agent=user_agent)
            raise ValueError("INVALID_CREDENTIALS")
        if user.status == 2:
            self._log_event(user.id, succeeded=False, reason=3, ip_str=ip_str, user_agent=user_agent)
            raise ValueError("ACCOUNT_LOCKED")
        if not security.verify_password(data.password, user.password_hash, user.password_salt, user.password_iters):
            user.failed_login_count = (user.failed_login_count or 0) + 1
            if settings.FAILED_LOGIN_LOCK_THRESHOLD > 0 and user.failed_login_count >= settings.FAILED_LOGIN_LOCK_THRESHOLD:
                user.status = 2  # 鎖定
            self._log_event(user.id, succeeded=False, reason=2, ip_str=ip_str, user_agent=user_agent)
            self.db.flush()
            raise ValueError("INVALID_CREDENTIALS")

        user.failed_login_count = 0
        user.last_login_at = datetime.utcnow()
        user.last_login_ip = security.pack_ip(ip_str)
        self._log_event(user.id, succeeded=True, reason=1, ip_str=ip_str, user_agent=user_agent)

        token = create_session(self.db, user_id=user.id, ip_bytes=user.last_login_ip, user_agent=user_agent)
        return user, token

    # ---------- Logout ----------
    def logout(self, session: UserSession):
        session.revoked_at = datetime.utcnow()
        self.db.flush()

    # ---------- Forgot Password ----------
    def request_password_reset(self, data: ForgotPasswordIn) -> str | None:
        user = UserRepository.find_for_login(self.db, data.identifier)
        if not user:
            # 不暴露使用者是否存在
            return None

        token_bytes = os.urandom(32)               # 32 bytes
        token_hex = token_bytes.hex()              # 64 hex chars
        token_hash = hashlib.sha256(token_bytes).digest()  # 32 bytes

        expires_at = datetime.utcnow() + timedelta(minutes=settings.RESET_TOKEN_TTL_MINUTES)

        pr = PasswordReset(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
            used_at=None,
        )
        self.db.add(pr)
        return token_hex

    # ---------- Reset Password ----------
    def reset_password(self, data: ResetPasswordIn) -> None:
        try:
            token_bytes = bytes.fromhex(data.token)
        except ValueError:
            raise ValueError("INVALID_TOKEN")

        token_hash = hashlib.sha256(token_bytes).digest()

        pr = self.db.execute(
            select(PasswordReset).where(
                PasswordReset.token_hash == token_hash,
                PasswordReset.used_at.is_(None),
                PasswordReset.expires_at > datetime.utcnow(),
            )
        ).scalar_one_or_none()

        if not pr:
            raise ValueError("INVALID_OR_EXPIRED_TOKEN")

        user = self.db.execute(select(User).where(User.id == pr.user_id)).scalar_one_or_none()
        if not user:
            raise ValueError("INVALID_TOKEN")

        new_hash, new_salt, new_iters = security.new_password_hash(data.new_password)
        user.password_hash = new_hash
        user.password_salt = new_salt
        user.password_iters = new_iters

        pr.used_at = datetime.utcnow()

        # 撤銷該使用者所有未撤銷 session（等於登出所有裝置）
        self.db.execute(
            update(UserSession)
            .where(UserSession.user_id == user.id, UserSession.revoked_at.is_(None))
            .values(revoked_at=datetime.utcnow())
        )
        self.db.flush()

    # ---------- Login Events ----------
    def _log_event(self, user_id: int | None, succeeded: bool, reason: int, ip_str: str | None, user_agent: str | None):
        ev = UserLoginEvent(
            user_id=(user_id or 0),
            succeeded=bool(succeeded),
            reason=int(reason),
            ip=security.pack_ip(ip_str),
            user_agent=(user_agent or "")[:255],
        )
        self.db.add(ev)
        
    def change_password(self, user: User, data: ChangePasswordIn) -> None:
        # 驗舊密碼
        if not security.verify_password(data.current_password, user.password_hash, user.password_salt, user.password_iters):
            raise ValueError("WRONG_PASSWORD")
        # 設新密碼
        new_hash, new_salt, new_iters = security.new_password_hash(data.new_password)
        user.password_hash = new_hash
        user.password_salt = new_salt
        user.password_iters = new_iters
        # 撤銷所有 sessions（含目前這顆；路由會清 cookie）
        from sqlalchemy import update
        from app.models.user import UserSession
        self.db.execute(
            update(UserSession)
            .where(UserSession.user_id == user.id, UserSession.revoked_at.is_(None))
            .values(revoked_at=datetime.utcnow())
        )
        self.db.flush()


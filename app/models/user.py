from sqlalchemy import Column, String, Integer, SmallInteger, DateTime, Boolean, func
from sqlalchemy.dialects.mysql import BIGINT, TINYINT, VARBINARY, VARCHAR
from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    username = Column(VARCHAR(50), nullable=False, unique=True)
    email = Column(VARCHAR(191), nullable=True, unique=True)
    phone = Column(VARCHAR(20), nullable=True, unique=True)

    # 這兩個名稱要與 SQL 一致！(password_salt / created_at)
    password_hash = Column(VARBINARY(64), nullable=False)
    password_salt = Column(VARBINARY(32), nullable=False)
    password_iters = Column(Integer, nullable=False)

    status = Column(TINYINT(unsigned=True), nullable=False, default=1)
    failed_login_count = Column(SmallInteger, nullable=False, default=0)
    last_login_at = Column(DateTime, nullable=True)
    last_login_ip = Column(VARBINARY(16), nullable=True)

    # 只保留這個，不要另外再有 mfa 欄位，避免 SAWarning
    mfa_enabled = Column(Boolean, nullable=False, default=False)

    created_at = Column(DateTime, nullable=False, server_default=func.current_timestamp())
    updated_at = Column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )


class UserLoginEvent(Base):
    __tablename__ = "user_login_events"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id = Column(BIGINT(unsigned=True), nullable=False, index=True)
    succeeded = Column(Boolean, nullable=False)
    reason = Column(TINYINT(unsigned=True), nullable=False)  # 1=成功,2=密碼錯誤,3=鎖定,4=不存在,5=MFA 失敗
    ip = Column(VARBINARY(16), nullable=True)
    user_agent = Column(String(255), nullable=True)
    occurred_at = Column(DateTime, nullable=False, server_default=func.current_timestamp())


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id = Column(BIGINT(unsigned=True), nullable=False, index=True)
    session_id = Column(String(64), nullable=False, unique=True)
    token_signature = Column(String(64), nullable=False)
    ip = Column(VARBINARY(16), nullable=True)
    user_agent = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.current_timestamp())
    last_seen_at = Column(DateTime, nullable=True, index=True)
    revoked_at = Column(DateTime, nullable=True)


class PasswordReset(Base):
    __tablename__ = "password_resets"

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id = Column(BIGINT(unsigned=True), nullable=False, index=True)
    token_hash = Column(VARBINARY(32), nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False, index=True)
    used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.current_timestamp())

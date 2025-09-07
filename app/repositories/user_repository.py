from sqlalchemy.orm import Session
from sqlalchemy import select, or_
from app.models.user import User
from app.core import security

class UserRepository:
    @staticmethod
    def get_by_username(db: Session, username: str) -> User | None:
        return db.execute(select(User).where(User.username == username)).scalar_one_or_none()

    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        return db.execute(select(User).where(User.email == email)).scalar_one_or_none()

    @staticmethod
    def get_by_phone(db: Session, phone: str) -> User | None:
        return db.execute(select(User).where(User.phone == phone)).scalar_one_or_none()

    @staticmethod
    def find_for_login(db: Session, identifier: str) -> User | None:
        return db.execute(
            select(User).where(
                or_(User.username == identifier, User.email == identifier, User.phone == identifier)
            )
        ).scalar_one_or_none()

    @staticmethod
    def create(db: Session, username: str, password: str, email: str | None, phone: str | None) -> User:
        ph, salt, iters = security.new_password_hash(password)
        user = User(
            username=username,
            email=email,
            phone=phone,
            password_hash=ph,
            password_salt=salt,
            password_iters=iters,
            status=1,
        )
        db.add(user)
        db.flush()
        return user

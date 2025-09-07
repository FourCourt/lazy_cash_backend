from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session

from app.deps.db import get_db
from app.deps.auth import get_current_session
from app.schemas.user import RegisterIn, UserOut
from app.services.auth_service import AuthService
from app.core.config import settings
from app.schemas.auth import LoginIn, ForgotPasswordIn, ResetPasswordIn, ChangePasswordIn
from app.services.mailer import send_reset_email
from app.repositories.user_repository import UserRepository

router = APIRouter(prefix="/auth", tags=["auth"])


def _set_cookie(response: Response, *, token: str, max_age: int) -> None:
    kwargs = dict(
        key=settings.COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=max_age,
        path="/",
    )
    if settings.COOKIE_DOMAIN:
        kwargs["domain"] = settings.COOKIE_DOMAIN
    response.set_cookie(**kwargs)


def _clear_cookie(response: Response) -> None:
    kwargs = dict(
        key=settings.COOKIE_NAME,
        value="",
        max_age=0,
        path="/",
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
    )
    if settings.COOKIE_DOMAIN:
        kwargs["domain"] = settings.COOKIE_DOMAIN
    response.set_cookie(**kwargs)


# Register
@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED, summary="使用者註冊")
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    svc = AuthService(db)
    try:
        user = svc.register(payload)
        db.commit()
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
            "status": user.status,
        }
    except ValueError as e:
        db.rollback()
        msg = str(e)
        if msg in {"USERNAME_TAKEN", "EMAIL_TAKEN", "PHONE_TAKEN"}:
            raise HTTPException(status_code=409, detail=msg)
        raise


# Login
@router.post("/login", response_model=UserOut, summary="使用者登入（建立 Session 並回傳 Cookie）")
def login(payload: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)):
    svc = AuthService(db)
    try:
        ip = request.client.host if request.client else None
        ua = request.headers.get("user-agent")
        user, token = svc.login(payload, ip_str=ip, user_agent=ua)

        max_age = settings.SESSION_TTL_DAYS * 24 * 60 * 60
        _set_cookie(response, token=token, max_age=max_age)

        db.commit()
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "phone": user.phone,
            "status": user.status,
        }
    except ValueError as e:
        db.rollback()
        msg = str(e)
        if msg == "ACCOUNT_LOCKED":
            raise HTTPException(status_code=423, detail=msg)
        elif msg == "INVALID_CREDENTIALS":
            raise HTTPException(status_code=401, detail=msg)
        raise


# Logout
@router.post("/logout", summary="登出並清除目前 Session")
def logout(response: Response, ctx=Depends(get_current_session), db: Session = Depends(get_db)):
    _, session = ctx
    svc = AuthService(db)
    svc.logout(session)
    _clear_cookie(response)
    db.commit()
    return {"ok": True}


# Me
@router.get("/me", response_model=UserOut, summary="取得目前登入使用者資訊")
def me(ctx=Depends(get_current_session)):
    user, _ = ctx
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "phone": user.phone,
        "status": user.status,
    }


# Forgot Password
@router.post("/forgot-password", summary="申請忘記密碼（產生 Reset Token 或寄送郵件）")
def forgot_password(payload: ForgotPasswordIn, db: Session = Depends(get_db)):
    svc = AuthService(db)
    token_hex = svc.request_password_reset(payload)
    db.commit()
    resp = {"ok": True}

    if settings.EXPOSE_RESET_TOKEN_IN_RESPONSE and token_hex:
        resp["token"] = token_hex

    if (not settings.EXPOSE_RESET_TOKEN_IN_RESPONSE) and token_hex and settings.RESET_LINK_BASE:
        user = UserRepository.find_for_login(db, payload.identifier)
        if user and user.email:
            reset_link = f"{settings.RESET_LINK_BASE}?token={token_hex}"
            try:
                send_reset_email(user.email, reset_link)
            except Exception:
                pass
    return resp


# Reset Password
@router.post("/reset-password", summary="重設密碼（使用 Reset Token）")
def reset_password(payload: ResetPasswordIn, db: Session = Depends(get_db)):
    svc = AuthService(db)
    try:
        svc.reset_password(payload)
        db.commit()
        return {"ok": True}
    except ValueError as e:
        db.rollback()
        msg = str(e)
        if msg in {"INVALID_TOKEN", "INVALID_OR_EXPIRED_TOKEN"}:
            raise HTTPException(status_code=400, detail=msg)
        raise


# Change Password
@router.post("/change-password", summary="變更密碼（需提供目前密碼）")
def change_password(payload: ChangePasswordIn, response: Response, ctx=Depends(get_current_session), db: Session = Depends(get_db)):
    user, _ = ctx
    svc = AuthService(db)
    try:
        svc.change_password(user, payload)
        _clear_cookie(response)
        db.commit()
        return {"ok": True}
    except ValueError as e:
        db.rollback()
        if str(e) == "WRONG_PASSWORD":
            raise HTTPException(status_code=400, detail="WRONG_PASSWORD")
        raise

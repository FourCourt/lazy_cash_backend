from fastapi import Request, HTTPException, status, Depends
from sqlalchemy.orm import Session

from app.deps.db import get_db
from app.core.config import settings
from app.core.session import verify_session_token
from app.models.user import User, UserSession
from app.services.rbac_service import RbacService

def get_current_session(request: Request, db: Session = Depends(get_db)) -> tuple[User, UserSession]:
    token = request.cookies.get(settings.COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="NOT_AUTHENTICATED")
    res = verify_session_token(db, token)
    if not res:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="INVALID_SESSION")
    return res

def require_permission(code: str):
    """
    產生一個 Depends，可用於路由層檢查「需要特定 permission」。
    使用方式：
      @router.get("/articles", dependencies=[Depends(require_permission("article.read"))])
    """
    def checker(ctx=Depends(get_current_session), db: Session = Depends(get_db)):
        user, _ = ctx
        svc = RbacService(db)
        codes = svc.get_permission_codes_for_user(user.id)
        if code not in codes:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
        return True
    return checker

def require_any_permission(*codes: str):
    """
    需要具備任一個 permission。
      @router.post("/articles", dependencies=[Depends(require_any_permission("article.write", "article.admin"))])
    """
    want = set(codes)
    def checker(ctx=Depends(get_current_session), db: Session = Depends(get_db)):
        user, _ = ctx
        svc = RbacService(db)
        have = set(svc.get_permission_codes_for_user(user.id))
        if want.isdisjoint(have):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="PERMISSION_DENIED")
        return True
    return checker
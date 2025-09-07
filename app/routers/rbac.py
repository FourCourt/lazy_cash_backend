from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.deps.db import get_db
from app.deps.auth import require_permission, get_current_session
from app.schemas.rbac import RoleCreate, RoleOut, PermissionCreate, PermissionOut, BindRolePermissionIn, AssignUserRoleIn, MyPermissionsOut
from app.services.rbac_service import RbacService

router = APIRouter(prefix="/rbac", tags=["rbac"])

# 建立角色（需要 rbac.admin）
@router.post("/roles", response_model=RoleOut, summary="建立角色", dependencies=[Depends(require_permission("rbac.admin"))])
def create_role(payload: RoleCreate, db: Session = Depends(get_db)):
    svc = RbacService(db)
    try:
        role = svc.create_role(payload)
        db.commit()
        return role
    except ValueError as e:
        db.rollback()
        if str(e) == "ROLE_CODE_TAKEN":
            raise HTTPException(status_code=409, detail="ROLE_CODE_TAKEN")
        raise

# 建立權限（需要 rbac.admin）
@router.post("/permissions", response_model=PermissionOut, summary="建立權限", dependencies=[Depends(require_permission("rbac.admin"))])
def create_permission(payload: PermissionCreate, db: Session = Depends(get_db)):
    svc = RbacService(db)
    try:
        perm = svc.create_permission(payload)
        db.commit()
        return perm
    except ValueError as e:
        db.rollback()
        if str(e) == "PERMISSION_CODE_TAKEN":
            raise HTTPException(status_code=409, detail="PERMISSION_CODE_TAKEN")
        raise

# 授權：角色綁定多個權限（需要 rbac.admin）
@router.post("/roles/bind-permissions", summary="角色綁定權限", dependencies=[Depends(require_permission("rbac.admin"))])
def bind_role_permissions(payload: BindRolePermissionIn, db: Session = Depends(get_db)):
    svc = RbacService(db)
    try:
        svc.bind_role_permissions(payload)
        db.commit()
        return {"ok": True}
    except ValueError as e:
        db.rollback()
        msg = str(e)
        if msg in {"ROLE_NOT_FOUND", "PERMISSION_NOT_FOUND"}:
            raise HTTPException(status_code=404, detail=msg)
        raise

# 指派：使用者綁定多個角色（需要 rbac.admin）
@router.post("/users/assign-roles", summary="使用者指派角色", dependencies=[Depends(require_permission("rbac.admin"))])
def assign_user_roles(payload: AssignUserRoleIn, db: Session = Depends(get_db)):
    svc = RbacService(db)
    try:
        svc.assign_user_roles(payload)
        db.commit()
        return {"ok": True}
    except ValueError as e:
        db.rollback()
        msg = str(e)
        if msg in {"USER_NOT_FOUND", "ROLE_NOT_FOUND"}:
            raise HTTPException(status_code=404, detail=msg)
        raise

# 取得「我」的權限清單（需要登入）
@router.get("/me/permissions", response_model=MyPermissionsOut, summary="取得目前登入者的權限清單")
def my_permissions(ctx=Depends(get_current_session), db: Session = Depends(get_db)):
    user, _ = ctx
    svc = RbacService(db)
    codes = svc.get_permission_codes_for_user(user.id)
    return {"permissions": codes}

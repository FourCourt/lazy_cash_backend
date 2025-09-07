from sqlalchemy.orm import Session
from app.repositories.rbac_repository import RbacRepository
from app.schemas.rbac import RoleCreate, PermissionCreate, BindRolePermissionIn, AssignUserRoleIn

class RbacService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = RbacRepository(db)

    # Roles
    def create_role(self, payload: RoleCreate):
        exists = self.repo.get_role_by_code(payload.code)
        if exists:
            raise ValueError("ROLE_CODE_TAKEN")
        return self.repo.create_role(payload)

    # Permissions
    def create_permission(self, payload: PermissionCreate):
        exists = self.repo.get_permission_by_code(payload.code)
        if exists:
            raise ValueError("PERMISSION_CODE_TAKEN")
        return self.repo.create_permission(payload)

    # Bind
    def bind_role_permissions(self, payload: BindRolePermissionIn):
        role = self.repo.get_role_by_code(payload.role_code)
        if not role:
            raise ValueError("ROLE_NOT_FOUND")
        perms = []
        for code in payload.permission_codes:
            p = self.repo.get_permission_by_code(code)
            if not p:
                raise ValueError("PERMISSION_NOT_FOUND")
            perms.append(p)
        self.repo.bind_role_permissions(role, perms)

    # Assign roles to user
    def assign_user_roles(self, payload: AssignUserRoleIn):
        user = self.repo.get_user_by_id(payload.user_id)
        if not user:
            raise ValueError("USER_NOT_FOUND")
        roles = []
        for c in payload.role_codes:
            r = self.repo.get_role_by_code(c)
            if not r:
                raise ValueError("ROLE_NOT_FOUND")
            roles.append(r)
        self.repo.assign_user_roles(user.id, roles)

    # Collect user's permission codes
    def get_permission_codes_for_user(self, user_id: int) -> list[str]:
        return self.repo.get_permission_codes_for_user(user_id)

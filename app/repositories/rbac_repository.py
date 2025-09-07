from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from app.models.rbac import Role, Permission, RolePermission, UserRole
from app.models.user import User

class RbacRepository:
    def __init__(self, db: Session):
        self.db = db

    # Roles
    def get_role_by_code(self, code: str) -> Role | None:
        return self.db.execute(select(Role).where(Role.code == code)).scalar_one_or_none()

    def create_role(self, data) -> Role:
        role = Role(**data.model_dump())
        self.db.add(role)
        self.db.flush()
        return role

    # Permissions
    def get_permission_by_code(self, code: str) -> Permission | None:
        return self.db.execute(select(Permission).where(Permission.code == code)).scalar_one_or_none()

    def create_permission(self, data) -> Permission:
        perm = Permission(**data.model_dump())
        self.db.add(perm)
        self.db.flush()
        return perm

    # Bind role-permission
    def bind_role_permissions(self, role: Role, permissions: list[Permission]) -> None:
        existing = {
            (rp.role_id, rp.permission_id)
            for rp in self.db.execute(
                select(RolePermission).where(RolePermission.role_id == role.id)
            ).scalars().all()
        }
        for p in permissions:
            key = (role.id, p.id)
            if key not in existing:
                self.db.add(RolePermission(role_id=role.id, permission_id=p.id))

    # Assign user-role
    def get_user_by_id(self, user_id: int) -> User | None:
        return self.db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()

    def assign_user_roles(self, user_id: int, roles: list[Role]) -> None:
        # 簡化處理：先刪除舊的再新增
        self.db.execute(delete(UserRole).where(UserRole.user_id == user_id))
        for r in roles:
            self.db.add(UserRole(user_id=user_id, role_id=r.id))

    # Collect permissions for a user (via roles)
    def get_permission_codes_for_user(self, user_id: int) -> list[str]:
        """
        以 ORM join 取代文字 SQL，避免 SQLAlchemy 2.x 的 text() 限制。
        SELECT DISTINCT p.code
        FROM permissions p
        JOIN role_permissions rp ON rp.permission_id = p.id
        JOIN user_roles ur ON ur.role_id = rp.role_id
        WHERE ur.user_id = :user_id
        """
        stmt = (
            select(Permission.code)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .join(UserRole, UserRole.role_id == RolePermission.role_id)
            .where(UserRole.user_id == user_id)
            .distinct()
        )
        rows = self.db.execute(stmt).all()
        return [row[0] for row in rows]

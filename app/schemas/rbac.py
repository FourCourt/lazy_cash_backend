from pydantic import BaseModel, Field
from typing import List

class RoleCreate(BaseModel):
    code: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    status: int = 1

class RoleOut(BaseModel):
    id: int
    code: str
    name: str
    description: str | None
    status: int

    class Config:
        from_attributes = True

class PermissionCreate(BaseModel):
    code: str = Field(min_length=1, max_length=150)
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None

class PermissionOut(BaseModel):
    id: int
    code: str
    name: str
    description: str | None

    class Config:
        from_attributes = True

class BindRolePermissionIn(BaseModel):
    role_code: str
    permission_codes: List[str]

class AssignUserRoleIn(BaseModel):
    user_id: int
    role_codes: List[str]

class MyPermissionsOut(BaseModel):
    permissions: List[str]

from pydantic import BaseModel, Field

class LoginIn(BaseModel):
    identifier: str = Field(min_length=3, max_length=191)  # username / email / phone
    password: str = Field(min_length=8, max_length=128)

class ForgotPasswordIn(BaseModel):
    identifier: str = Field(min_length=3, max_length=191)

class ResetPasswordIn(BaseModel):
    token: str = Field(min_length=64, max_length=128)  # 我們回傳 64字元 hex
    new_password: str = Field(min_length=8, max_length=128)

class ChangePasswordIn(BaseModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)

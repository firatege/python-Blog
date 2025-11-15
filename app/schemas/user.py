from pydantic import BaseModel, EmailStr
from datetime import datetime
from app.models.user import UserRole




class UserResponse(BaseModel):
    """Kullanıcı response şeması"""
    id: int
    username: str
    email: str
    full_name: str | None = None
    is_active: bool
    role: UserRole

    class Config:
        from_attributes = True


class UserDetailResponse(UserResponse):
    """Detaylı kullanıcı bilgisi (admin için)"""
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True



class UserUpdate(BaseModel):
    """Kullanıcı güncelleme şeması"""
    username: str | None = None
    email: EmailStr | None = None
    full_name: str | None = None


class UserUpdateAdmin(BaseModel):
    """Admin tarafından kullanıcı güncelleme (role değiştirebilir)"""
    username: str | None = None
    email: EmailStr | None = None
    full_name: str | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class UserCreateModel(BaseModel):
    """Kullanıcı oluşturma şeması"""
    username: str
    email: EmailStr
    password: str
    full_name: str | None = None
    role: UserRole | None = UserRole.USER
    is_active: bool | None = True
    class Config:
        from_attributes = True


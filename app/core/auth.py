# app/core/auth.py
from datetime import datetime, timedelta, timezone
from typing import Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.user import get_user_by_username
from app.models.user import User, UserRole
from app.core.config import settings


# ============================================================
# CONFIGURATION
# ============================================================

# Şifre hashleme ayarları
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")


# ============================================================
# PASSWORD OPERATIONS
# ============================================================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Girilen şifre ile hash'i karşılaştır

    Args:
        plain_password: Düz metin şifre
        hashed_password: Hash'lenmiş şifre

    Returns:
        True ise şifre eşleşir
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Şifreyi hashle

    Args:
        password: Düz metin şifre

    Returns:
        Hash'lenmiş şifre
    """
    return pwd_context.hash(password)


# ============================================================
# JWT TOKEN OPERATIONS
# ============================================================

def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """
    JWT token oluştur

    Args:
        data: Token içine konulacak veri (örn: {"sub": "username", "user_id": 1})
        expires_delta: Token geçerlilik süresi

    Returns:
        JWT token string
    """
    to_encode = data.copy()

    # Token son kullanma tarihini belirle
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    # Token'ı secret key ile imzala
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET,  # ✅ JWT_SECRET kullan
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict[str, Any]:
    """
    JWT token'ı decode et

    Args:
        token: JWT token string

    Returns:
        Token içindeki payload (dict)

    Raises:
        HTTPException: Token geçersiz veya süresi dolmuşsa
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,  # ✅ JWT_SECRET kullan
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


# ============================================================
# USER AUTHENTICATION
# ============================================================

async def authenticate_user(db: AsyncSession, username: str, password: str) -> User | None:
    """
    Kullanıcı adı ve şifre ile kimlik doğrula

    Args:
        db: Database session
        username: Kullanıcı adı
        password: Düz metin şifre

    Returns:
        User nesnesi (başarılıysa) veya None
    """
    user = await get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if not user.is_active:
        return None
    return user



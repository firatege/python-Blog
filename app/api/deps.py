#deps
from fastapi import Depends, HTTPException, status,Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db  # ✅ Import from session.py
from app.crud.user import get_user_by_username
from app.models.user import User, UserRole


# Import auth utilities (after defining get_db to avoid circular import)
from app.core.auth import oauth2_scheme, decode_access_token


# ============================================================
# DEPENDENCIES FOR CURRENT USER
# ============================================================

async def get_current_user(
    token: str = Depends(oauth2_scheme),  # ✅ Use oauth2_scheme
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Token'dan mevcut kullanıcıyı al

    Protected endpoint'lerde kullanılır:
    @router.get("/protected")
    async def protected_route(current_user: User = Depends(get_current_user)):
        ...

    Args:
        token: JWT token (Authorization header'dan otomatik alınır)
        db: Database session

    Returns:
        User nesnesi

    Raises:
        HTTPException: Token geçersiz veya kullanıcı bulunamazsa
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Token'ı decode et
    payload = decode_access_token(token)

    # Kullanıcı adını al
    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception

    # Kullanıcıyı database'den çek
    user = await get_user_by_username(db, username=username)
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Aktif kullanıcıyı al (ek kontrol)

    Args:
        current_user: get_current_user'dan gelen kullanıcı

    Returns:
        User nesnesi

    Raises:
        HTTPException: Kullanıcı aktif değilse
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Admin kullanıcıyı al (sadece admin'ler erişebilir)

    Kullanım:
    @router.delete("/users/{user_id}")
    async def delete_user(
        user_id: int,
        admin: User = Depends(get_current_admin_user)
    ):
        # Sadece admin'ler buraya erişebilir
        ...

    Args:
        current_user: get_current_user'dan gelen kullanıcı

    Returns:
        Admin User nesnesi

    Raises:
        HTTPException: Kullanıcı admin değilse
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. Admin access required."
        )
    return current_user



async def get_refresh_token_from_cookie(request: Request) -> str:
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing"
        )
    return token


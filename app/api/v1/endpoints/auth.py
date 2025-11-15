from datetime import  timedelta
from fastapi import APIRouter, Depends, status,Response
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.core.auth import (
    authenticate_user,
    create_access_token,
    get_password_hash, decode_access_token,
)
from app.core.config import settings
from app.crud.user import email_exists,create_user
from app.schemas.auth import UserRegister,UserLogin
from app.schemas.user import UserResponse
from app.models.user import User
from app.api.deps import get_db, get_current_user,get_refresh_token_from_cookie


auth_router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

@auth_router.post("/register")
async def register(
    user_in: UserRegister,
    db: AsyncSession = Depends(get_db),
):
    """ Create a new user account"""
    if await email_exists(db,str(user_in.email)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    hashed_password = get_password_hash(user_in.password)
    await create_user(
        db,
        username=user_in.username,
        email=str(user_in.email),
        full_name=user_in.full_name,
        hashed_password=hashed_password,
    )


    return JSONResponse(
        status_code=status.HTTP_201_CREATED,
        content={"message": "User registered successfully"},
    )

@auth_router.post("/login")
async def login(
    user_in: UserLogin,
    response: Response,
    db: AsyncSession = Depends(get_db)
):
    """ Authenticate user and return JWT token"""
    user = await authenticate_user(db, user_in.username, user_in.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    refresh_token_expires = timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role,"refresh": False},
        expires_delta=access_token_expires,
    )
    refresh_token = create_access_token(
        data={"sub": str(user.id), "role": user.role, "refresh": True},
        expires_delta=refresh_token_expires,
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,  # JS erişemez
        secure=False,  # HTTPS zorunlu (production) //TEST
        samesite="strict",  # CSRF riskini azaltır
        max_age=60 * 60 * 24 * 7  # 7 gün
    )
    return {"access_token": access_token, "token_type": "bearer"}


@auth_router.post("/refresh")
async def refresh_token(
    refresh_token: str | None = Depends(get_refresh_token_from_cookie),
):
    """ Refresh access token using refresh token from cookie"""
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_access_token(refresh_token)
    if not payload.get("refresh"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id: str = payload.get("sub")
    role: str = payload.get("role")

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_id, "role": role, "refresh": False},
        expires_delta=access_token_expires,
    )

    return {"access_token": access_token, "token_type": "bearer"}

@auth_router.post("/logout")
async def logout(response: Response):
    """ Logout user by clearing refresh token cookie"""
    response.delete_cookie(key="refresh_token")
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": "Logged out successfully"},
    )

@auth_router.get("/me", response_model=UserResponse)
async def read_current_user(
    current_user: User = Depends(get_current_user)
):
    """ Get current authenticated user"""
    return current_user





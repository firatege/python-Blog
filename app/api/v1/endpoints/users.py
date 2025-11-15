# app/api/v1/endpoints/users.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List


from app.api.deps import get_current_user, get_current_admin_user,get_db
from app.schemas.user import (
    UserResponse,
    UserDetailResponse,
    UserUpdate,
    UserUpdateAdmin
)
from app.models.user import User, UserRole
from app.crud import user as crud_user

router = APIRouter()


# ============================================================
# PUBLIC ENDPOINTS (Kimlik doğrulama gerekmez)
# ============================================================

@router.get("/{user_id}", response_model=UserResponse, tags=["users"])
async def get_user_by_id(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Kullanıcı bilgilerini ID ile getir (public)

    - **user_id**: Kullanıcı ID
    """
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


# ============================================================
# AUTHENTICATED USER ENDPOINTS (Giriş yapmış kullanıcılar)
# ============================================================

@router.get("/me/profile", response_model=UserDetailResponse, tags=["users"])
async def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Kendi profil bilgilerini getir

    Requires: Authentication
    """
    return current_user


@router.put("/me/profile", response_model=UserResponse, tags=["users"])
async def update_my_profile(
    user_update: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Kendi profil bilgilerini güncelle

    Requires: Authentication

    - **username**: Yeni kullanıcı adı (opsiyonel)
    - **email**: Yeni email (opsiyonel)
    - **full_name**: Yeni tam ad (opsiyonel)
    """
    # Sadece doldurulan alanları güncelle
    update_data = user_update.model_dump(exclude_unset=True)

    # Username benzersizlik kontrolü
    if "username" in update_data:
        existing = await crud_user.get_user_by_username(db, update_data["username"])
        if existing and existing.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )

    # Email benzersizlik kontrolü
    if "email" in update_data:
        existing = await crud_user.get_user_by_email(db, update_data["email"])
        if existing and existing.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

    updated_user = await crud_user.update_user(db, current_user.id, update_data)
    return updated_user


@router.get("/me/blogs", response_model=List[dict], tags=["users"])
async def get_my_blogs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Kendi bloglarımı listele

    Requires: Authentication
    """
    from app.crud.blog import get_blogs_by_user
    blogs = await get_blogs_by_user(db, current_user.id)
    return blogs


# ============================================================
# ADMIN ONLY ENDPOINTS (Sadece adminler)
# ============================================================

@router.get("/", response_model=List[UserResponse], tags=["admin"])
async def list_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Tüm kullanıcıları listele (Admin only)

    Requires: Admin role

    - **skip**: Kaç kayıt atlansın
    - **limit**: Maksimum kaç kayıt getirsin
    """
    users = await crud_user.get_users(db, skip=skip, limit=limit)
    return users


@router.get("/role/{role}", response_model=List[UserResponse], tags=["admin"])
async def list_users_by_role(
    role: UserRole,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Role göre kullanıcıları listele (Admin only)

    Requires: Admin role

    - **role**: admin veya user
    - **skip**: Kaç kayıt atlansın
    - **limit**: Maksimum kaç kayıt getirsin
    """
    users = await crud_user.get_users_by_role(db, role=role, skip=skip, limit=limit)
    return users


@router.get("/search/", response_model=List[UserResponse], tags=["admin"])
async def search_users(
    q: str = Query(..., min_length=2),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Kullanıcı ara (full_name'de arama yapar) (Admin only)

    Requires: Admin role

    - **q**: Arama terimi (min 2 karakter)
    - **skip**: Kaç kayıt atlansın
    - **limit**: Maksimum kaç kayıt getirsin
    """
    users = await crud_user.get_users_by_full_name_search(
        db, search_term=q, skip=skip, limit=limit
    )
    return users


@router.put("/{user_id}", response_model=UserResponse, tags=["admin"])
async def update_user_by_admin(
    user_id: int,
    user_update: UserUpdateAdmin,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Kullanıcıyı güncelle (Admin only)

    Requires: Admin role

    Admin role değiştirebilir ve is_active ayarlayabilir

    - **user_id**: Güncellenecek kullanıcı ID
    """
    # Kullanıcı var mı kontrol et
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Sadece doldurulan alanları güncelle
    update_data = user_update.model_dump(exclude_unset=True)

    # Username benzersizlik kontrolü
    if "username" in update_data:
        existing = await crud_user.get_user_by_username(db, update_data["username"])
        if existing and existing.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )

    # Email benzersizlik kontrolü
    if "email" in update_data:
        existing = await crud_user.get_user_by_email(db, update_data["email"])
        if existing and existing.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

    updated_user = await crud_user.update_user(db, user_id, update_data)
    return updated_user


@router.post("/{user_id}/promote", response_model=UserResponse, tags=["admin"])
async def promote_user_to_admin(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Kullanıcıyı admin yap (Admin only)

    Requires: Admin role

    - **user_id**: Admin yapılacak kullanıcı ID
    """
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if user.role == UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already an admin"
        )

    promoted_user = await crud_user.promote_to_admin(db, user_id)
    return promoted_user


@router.post("/{user_id}/demote", response_model=UserResponse, tags=["admin"])
async def demote_admin_to_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Admin'i normal kullanıcı yap (Admin only)

    Requires: Admin role

    - **user_id**: Normal kullanıcı yapılacak admin ID
    """
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    if user.role == UserRole.USER:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already a regular user"
        )

    # Kendi kendini demote edemez
    if user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot demote yourself"
        )

    demoted_user = await crud_user.demote_to_user(db, user_id)
    return demoted_user


@router.post("/{user_id}/deactivate", response_model=UserResponse, tags=["admin"])
async def deactivate_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Kullanıcıyı deaktif et (soft delete) (Admin only)

    Requires: Admin role

    - **user_id**: Deaktif edilecek kullanıcı ID
    """
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Kendi kendini deaktif edemez
    if user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot deactivate yourself"
        )

    deactivated_user = await crud_user.deactivate_user(db, user_id)
    return deactivated_user


@router.post("/{user_id}/activate", response_model=UserResponse, tags=["admin"])
async def activate_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Deaktif kullanıcıyı aktif et (Admin only)

    Requires: Admin role

    - **user_id**: Aktif edilecek kullanıcı ID
    """
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    activated_user = await crud_user.activate_user(db, user_id)
    return activated_user


@router.delete("/{user_id}", tags=["admin"])
async def delete_user_permanently(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Kullanıcıyı kalıcı olarak sil (hard delete) (Admin only)

    Requires: Admin role

    ⚠️ DİKKAT: Bu işlem geri alınamaz!

    - **user_id**: Silinecek kullanıcı ID
    """
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Kendi kendini silemez
    if user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete yourself"
        )

    result = await crud_user.delete_user(db, user_id)
    return result


# ============================================================
# STATS ENDPOINTS (Admin only)
# ============================================================

@router.get("/stats/summary", tags=["admin"])
async def get_users_stats(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin_user)
):
    """
    Kullanıcı istatistikleri (Admin only)

    Requires: Admin role
    """
    total_users = await crud_user.get_users_count(db)
    admin_count = await crud_user.get_admin_count(db)

    return {
        "total_users": total_users,
        "admin_count": admin_count,
        "regular_users": total_users - admin_count
    }


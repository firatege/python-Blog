# app/crud/user.py
from typing import Any, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from ..models.user import User, UserRole


# ============================================================
# CREATE OPERATIONS
# ============================================================

async def create_user(
        db: AsyncSession,
        username: str,
        email: str,
        full_name: str,
        hashed_password: str,
        role: UserRole = UserRole.USER
) -> User:
    """
    Yeni kullanıcı oluştur

    Args:
        db: Database session
        username: Kullanıcı adı (unique)
        email: E-posta adresi (unique)
        full_name: Tam ad
        hashed_password: Hash'lenmiş şifre
        role: Kullanıcı rolü (default: USER)

    Returns:
        Oluşturulan User nesnesi

    Raises:
        IntegrityError: Username veya email zaten varsa
    """
    db_user = User(
        username=username,
        email=email,
        full_name=full_name,
        hashed_password=hashed_password,
        role=role
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def create_users_bulk(
        db: AsyncSession,
        users_data: list[dict[str, Any]]
) -> list[User]:
    """
    Toplu kullanıcı oluşturma

    Args:
        db: Database session
        users_data: Kullanıcı bilgileri listesi
            [{"username": "user1", "email": "user1@example.com", ...}, ...]

    Returns:
        Oluşturulan User nesneleri listesi
    """
    db_users = [User(**user_data) for user_data in users_data]
    db.add_all(db_users)
    await db.commit()

    # Refresh işlemi her bir nesne için
    for user in db_users:
        await db.refresh(user)

    return db_users


# ============================================================
# READ OPERATIONS (Single)
# ============================================================

async def get_user(db: AsyncSession, user_id: int) -> User | None:
    """
    ID'ye göre kullanıcı getir

    Args:
        db: Database session
        user_id: Kullanıcı ID

    Returns:
        User nesnesi veya None
    """
    return await db.get(User, user_id)


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    """
    Username'e göre kullanıcı getir

    Args:
        db: Database session
        username: Kullanıcı adı

    Returns:
        User nesnesi veya None
    """
    result = await db.execute(
        select(User).where(User.username == username)
    )
    return result.scalars().first()


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    """
    Email'e göre kullanıcı getir

    Args:
        db: Database session
        email: E-posta adresi

    Returns:
        User nesnesi veya None
    """
    result = await db.execute(
        select(User).where(User.email == email)
    )
    return result.scalars().first()


# ============================================================
# READ OPERATIONS (Multiple)
# ============================================================

async def get_users(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
) -> Sequence[User]:
    """
    Tüm kullanıcıları listele (pagination ile)

    Args:
        db: Database session
        skip: Kaç kayıt atlansın (default: 0)
        limit: Maksimum kaç kayıt getirsin (default: 100)

    Returns:
        User nesneleri listesi
    """
    result = await db.execute(
        select(User).offset(skip).limit(limit).order_by(User.id)
    )
    return result.scalars().all()


async def get_users_count(db: AsyncSession) -> int:
    """
    Toplam kullanıcı sayısını getir

    Args:
        db: Database session

    Returns:
        Toplam kullanıcı sayısı
    """
    result = await db.execute(select(func.count(User.id)))
    return result.scalar() or 0


async def get_users_by_full_name_search(
        db: AsyncSession,
        search_term: str,
        skip: int = 0,
        limit: int = 100
) -> Sequence[User]:
    """
    Tam ada göre kullanıcı ara (ILIKE ile)

    Args:
        db: Database session
        search_term: Arama terimi
        skip: Kaç kayıt atlansın
        limit: Maksimum kaç kayıt getirsin

    Returns:
        Eşleşen User nesneleri listesi
    """
    result = await db.execute(
        select(User)
        .where(User.full_name.ilike(f'%{search_term}%'))
        .offset(skip)
        .limit(limit)
        .order_by(User.full_name)
    )
    return result.scalars().all()


async def get_active_users(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
) -> Sequence[User]:
    """
    Aktif kullanıcıları listele (is_active=True olanlar)

    Not: User modelinde is_active kolonu olmalı

    Args:
        db: Database session
        skip: Kaç kayıt atlansın
        limit: Maksimum kaç kayıt getirsin

    Returns:
        Aktif User nesneleri listesi
    """
    result = await db.execute(
        select(User)
        .where(User.is_active == True)
        .offset(skip)
        .limit(limit)
        .order_by(User.id)
    )
    return result.scalars().all()


# ============================================================
# UPDATE OPERATIONS
# ============================================================

async def update_user(
        db: AsyncSession,
        user_id: int,
        updates: dict[str, Any]
) -> User | None:
    """
    Kullanıcıyı güncelle

    Args:
        db: Database session
        user_id: Güncellenecek kullanıcının ID'si
        updates: Güncellenecek alanlar (dict)
            Örnek: {"full_name": "New Name", "email": "new@example.com"}

    Returns:
        Güncellenmiş User nesnesi veya None (kullanıcı bulunamazsa)

    Raises:
        IntegrityError: Unique constraint ihlali durumunda
    """
    db_user = await get_user(db, user_id)
    if not db_user:
        return None

    # Güncellenebilir alanlar kontrolü (güvenlik için)
    allowed_fields = {'username', 'email', 'full_name', 'hashed_password', 'is_active', 'role'}
    filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}

    for key, value in filtered_updates.items():
        setattr(db_user, key, value)

    await db.commit()
    await db.refresh(db_user)
    return db_user


async def update_user_password(
        db: AsyncSession,
        user_id: int,
        new_hashed_password: str
) -> User | None:
    """
    Kullanıcı şifresini güncelle

    Args:
        db: Database session
        user_id: Kullanıcı ID
        new_hashed_password: Yeni hash'lenmiş şifre

    Returns:
        Güncellenmiş User nesnesi veya None
    """
    return await update_user(db, user_id, {"hashed_password": new_hashed_password})


async def deactivate_user(db: AsyncSession, user_id: int) -> User | None:
    """
    Kullanıcıyı pasif yap (soft delete)

    Args:
        db: Database session
        user_id: Kullanıcı ID

    Returns:
        Güncellenmiş User nesnesi veya None
    """
    return await update_user(db, user_id, {"is_active": False})


async def activate_user(db: AsyncSession, user_id: int) -> User | None:
    """
    Kullanıcıyı aktif yap

    Args:
        db: Database session
        user_id: Kullanıcı ID

    Returns:
        Güncellenmiş User nesnesi veya None
    """
    return await update_user(db, user_id, {"is_active": True})


# ============================================================
# DELETE OPERATIONS
# ============================================================

async def delete_user(db: AsyncSession, user_id: int) -> dict[str, str]:
    """
    Kullanıcıyı kalıcı olarak sil (hard delete)

    Args:
        db: Database session
        user_id: Silinecek kullanıcının ID'si

    Returns:
        Status ve mesaj içeren dict
        {"status": "success" | "error", "message": "..."}
    """
    db_user = await get_user(db, user_id)

    if not db_user:
        return {
            "status": "error",
            "message": f"User with id {user_id} does not exist."
        }

    await db.delete(db_user)
    await db.commit()

    return {
        "status": "success",
        "message": f"User '{db_user.username}' (id: {user_id}) has been deleted."
    }


async def delete_users_bulk(db: AsyncSession, user_ids: list[int]) -> dict[str, Any]:
    """
    Toplu kullanıcı silme

    Args:
        db: Database session
        user_ids: Silinecek kullanıcı ID listesi

    Returns:
        Silme sonucu
        {
            "status": "success",
            "deleted_count": 5,
            "not_found": [10, 15]
        }
    """
    deleted_count = 0
    not_found = []

    for user_id in user_ids:
        db_user = await get_user(db, user_id)
        if db_user:
            await db.delete(db_user)
            deleted_count += 1
        else:
            not_found.append(user_id)

    await db.commit()

    return {
        "status": "success" if deleted_count > 0 else "error",
        "deleted_count": deleted_count,
        "not_found": not_found
    }


# ============================================================
# UTILITY OPERATIONS
# ============================================================

async def user_exists_by_email(db: AsyncSession, user_id: int) -> bool:
    """
    Kullanıcının var olup olmadığını kontrol et

    Args:
        db: Database session
        user_id: Kullanıcı ID

    Returns:
        True ise kullanıcı var, False ise yok
    """
    result = await db.execute(
        select(User.id).where(User.id == user_id)
    )
    return result.scalar() is not None


async def username_exists(db: AsyncSession, username: str) -> bool:
    """
    Username'in kullanılıp kullanılmadığını kontrol et

    Args:
        db: Database session
        username: Kullanıcı adı

    Returns:
        True ise username kullanılıyor
    """
    result = await db.execute(
        select(User.id).where(User.username == username)
    )
    return result.scalar() is not None


async def email_exists(db: AsyncSession, email: str) -> bool:
    """
    Email'in kullanılıp kullanılmadığını kontrol et

    Args:
        db: Database session
        email: E-posta adresi

    Returns:
        True ise email kullanılıyor
    """
    result = await db.execute(
        select(User.id).where(User.email == email)
    )
    return result.scalar() is not None


# ============================================================
# ROLE OPERATIONS
# ============================================================

async def get_users_by_role(
        db: AsyncSession,
        role: UserRole,
        skip: int = 0,
        limit: int = 100
) -> Sequence[User]:
    """
    Role göre kullanıcıları listele

    Args:
        db: Database session
        role: Kullanıcı rolü (ADMIN veya USER)
        skip: Kaç kayıt atlansın
        limit: Maksimum kaç kayıt getirsin

    Returns:
        Belirtilen role sahip kullanıcılar
    """
    result = await db.execute(
        select(User)
        .where(User.role == role)
        .offset(skip)
        .limit(limit)
        .order_by(User.id)
    )
    return result.scalars().all()


async def promote_to_admin(db: AsyncSession, user_id: int) -> User | None:
    """
    Kullanıcıyı admin yap

    Args:
        db: Database session
        user_id: Kullanıcı ID

    Returns:
        Güncellenmiş User nesnesi veya None
    """
    return await update_user(db, user_id, {"role": UserRole.ADMIN})


async def demote_to_user(db: AsyncSession, user_id: int) -> User | None:
    """
    Admin'i normal kullanıcı yap

    Args:
        db: Database session
        user_id: Kullanıcı ID

    Returns:
        Güncellenmiş User nesnesi veya None
    """
    return await update_user(db, user_id, {"role": UserRole.USER})


async def is_admin(db: AsyncSession, user_id: int) -> bool:
    """
    Kullanıcının admin olup olmadığını kontrol et

    Args:
        db: Database session
        user_id: Kullanıcı ID

    Returns:
        True ise kullanıcı admin
    """
    user = await get_user(db, user_id)
    return user.role == UserRole.ADMIN if user else False


async def get_admin_count(db: AsyncSession) -> int:
    """
    Toplam admin sayısını getir

    Args:
        db: Database session

    Returns:
        Admin kullanıcı sayısı
    """
    result = await db.execute(
        select(func.count(User.id)).where(User.role == UserRole.ADMIN)
    )
    return result.scalar() or 0



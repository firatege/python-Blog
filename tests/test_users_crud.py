# tests/test_users_crud.py
"""
User CRUD operations tests (Database layer)
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import user as crud_user
from app.models.user import UserRole
from app.core.auth import get_password_hash


# ============================================================
# CREATE TESTS
# ============================================================

@pytest.mark.asyncio
async def test_create_user_success(db: AsyncSession):
    """
    ✅ Kullanıcı oluşturma başarılı
    """
    user = await crud_user.create_user(
        db=db,
        username="crudtest",
        email="crud@test.com",
        full_name="CRUD Test",
        hashed_password=get_password_hash("password123"),
        role=UserRole.USER
    )

    assert user.id is not None
    assert user.username == "crudtest"
    assert user.email == "crud@test.com"
    assert user.role == UserRole.USER
    assert user.is_active == 1


@pytest.mark.asyncio
async def test_create_admin_user(db: AsyncSession):
    """
    ✅ Admin kullanıcı oluşturma
    """
    admin = await crud_user.create_user(
        db=db,
        username="admintest",
        email="admin@test.com",
        full_name="Admin Test",
        hashed_password=get_password_hash("admin123"),
        role=UserRole.ADMIN
    )

    assert admin.role == UserRole.ADMIN


# ============================================================
# READ TESTS
# ============================================================

@pytest.mark.asyncio
async def test_get_user_by_id(db: AsyncSession, test_user):
    """
    ✅ ID ile kullanıcı getirme
    """
    user = await crud_user.get_user(db, test_user.id)

    assert user is not None
    assert user.id == test_user.id
    assert user.username == test_user.username


@pytest.mark.asyncio
async def test_get_user_by_id_not_found(db: AsyncSession):
    """
    ❌ Olmayan kullanıcı None döner
    """
    user = await crud_user.get_user(db, 99999)

    assert user is None


@pytest.mark.asyncio
async def test_get_user_by_username(db: AsyncSession, test_user):
    """
    ✅ Username ile kullanıcı getirme
    """
    user = await crud_user.get_user_by_username(db, test_user.username)

    assert user is not None
    assert user.username == test_user.username


@pytest.mark.asyncio
async def test_get_user_by_email(db: AsyncSession, test_user):
    """
    ✅ Email ile kullanıcı getirme
    """
    user = await crud_user.get_user_by_email(db, test_user.email)

    assert user is not None
    assert user.email == test_user.email


@pytest.mark.asyncio
async def test_get_users_list(db: AsyncSession, test_user, test_admin):
    """
    ✅ Tüm kullanıcıları listeleme
    """
    users = await crud_user.get_users(db, skip=0, limit=10)

    assert len(users) >= 2  # En az test_user ve test_admin
    usernames = [u.username for u in users]
    assert test_user.username in usernames
    assert test_admin.username in usernames


@pytest.mark.asyncio
async def test_get_users_pagination(db: AsyncSession):
    """
    ✅ Pagination çalışıyor mu
    """
    # 5 kullanıcı oluştur
    for i in range(5):
        await crud_user.create_user(
            db=db,
            username=f"paginationuser{i}",
            email=f"pagination{i}@test.com",
            full_name=f"Pagination User {i}",
            hashed_password=get_password_hash("pass123")
        )

    # İlk 2 kullanıcı
    page1 = await crud_user.get_users(db, skip=0, limit=2)
    assert len(page1) == 2

    # Sonraki 2 kullanıcı
    page2 = await crud_user.get_users(db, skip=2, limit=2)
    assert len(page2) == 2

    # Farklı kullanıcılar olmalı
    assert page1[0].id != page2[0].id


@pytest.mark.asyncio
async def test_get_users_by_role(db: AsyncSession, test_user, test_admin):
    """
    ✅ Role göre filtreleme
    """
    # Admin'leri getir
    admins = await crud_user.get_users_by_role(
        db,
        role=UserRole.ADMIN
    )

    assert len(admins) >= 1
    assert all(u.role == UserRole.ADMIN for u in admins)
    assert test_admin.username in [u.username for u in admins]

    # Normal kullanıcıları getir
    users = await crud_user.get_users_by_role(
        db,
        role=UserRole.USER
    )

    assert len(users) >= 1
    assert all(u.role == UserRole.USER for u in users)


@pytest.mark.asyncio
async def test_get_users_by_full_name_search(db: AsyncSession):
    """
    ✅ Full name'de arama
    """
    # Test kullanıcıları oluştur
    await crud_user.create_user(
        db=db,
        username="john_doe",
        email="john@test.com",
        full_name="John Doe",
        hashed_password=get_password_hash("pass123")
    )

    await crud_user.create_user(
        db=db,
        username="jane_smith",
        email="jane@test.com",
        full_name="Jane Smith",
        hashed_password=get_password_hash("pass123")
    )

    # "john" ara
    results = await crud_user.get_users_by_full_name_search(
        db,
        search_term="john"
    )

    assert len(results) >= 1
    assert any("john" in u.full_name.lower() for u in results)


# ============================================================
# UPDATE TESTS
# ============================================================

@pytest.mark.asyncio
async def test_update_user_success(db: AsyncSession, test_user):
    """
    ✅ Kullanıcı güncelleme
    """
    updated = await crud_user.update_user(
        db,
        test_user.id,
        {"full_name": "Updated Name", "email": "updated@test.com"}
    )

    assert updated.full_name == "Updated Name"
    assert updated.email == "updated@test.com"
    assert updated.username == test_user.username  # Değiştirilmedi


@pytest.mark.asyncio
async def test_update_user_not_found(db: AsyncSession):
    """
    ❌ Olmayan kullanıcı güncelleme
    """
    result = await crud_user.update_user(
        db,
        99999,
        {"full_name": "New Name"}
    )

    assert result is None


@pytest.mark.asyncio
async def test_promote_to_admin(db: AsyncSession, test_user):
    """
    ✅ Kullanıcıyı admin yapma
    """
    assert test_user.role == UserRole.USER  # Başlangıçta USER

    promoted = await crud_user.promote_to_admin(db, test_user.id)

    assert promoted.role == UserRole.ADMIN


@pytest.mark.asyncio
async def test_demote_to_user(db: AsyncSession, test_admin):
    """
    ✅ Admin'i normal kullanıcı yapma
    """
    assert test_admin.role == UserRole.ADMIN  # Başlangıçta ADMIN

    demoted = await crud_user.demote_to_user(db, test_admin.id)

    assert demoted.role == UserRole.USER


@pytest.mark.asyncio
async def test_activate_deactivate_user(db: AsyncSession, test_user):
    """
    ✅ Kullanıcı aktif/pasif yapma
    """
    # Deaktif et
    deactivated = await crud_user.deactivate_user(db, test_user.id)
    assert deactivated.is_active == False

    # Aktif et
    activated = await crud_user.activate_user(db, test_user.id)
    assert activated.is_active == True


# ============================================================
# DELETE TESTS
# ============================================================

@pytest.mark.asyncio
async def test_delete_user_success(db: AsyncSession):
    """
    ✅ Kullanıcı silme
    """
    # Kullanıcı oluştur
    user = await crud_user.create_user(
        db=db,
        username="todelete",
        email="delete@test.com",
        full_name="To Delete",
        hashed_password=get_password_hash("pass123")
    )

    user_id = user.id

    # Sil
    result = await crud_user.delete_user(db, user_id)

    assert result["status"] == "success"

    # Silindi mi kontrol et
    deleted_user = await crud_user.get_user(db, user_id)
    assert deleted_user is None


@pytest.mark.asyncio
async def test_delete_user_not_found(db: AsyncSession):
    """
    ❌ Olmayan kullanıcı silme
    """
    result = await crud_user.delete_user(db, 99999)

    assert result["status"] == "error"
    assert "does not exist" in result["message"]


# ============================================================
# UTILITY TESTS
# ============================================================

@pytest.mark.asyncio
async def test_user_exists(db: AsyncSession, test_user):
    """
    ✅ Kullanıcı var mı kontrolü
    """
    exists = await crud_user.user_exists(db, test_user.id)
    assert exists is True

    not_exists = await crud_user.user_exists(db, 99999)
    assert not_exists is False


@pytest.mark.asyncio
async def test_username_exists(db: AsyncSession, test_user):
    """
    ✅ Username kullanımda mı kontrolü
    """
    exists = await crud_user.username_exists(db, test_user.username)
    assert exists is True

    not_exists = await crud_user.username_exists(db, "nonexistent")
    assert not_exists is False


@pytest.mark.asyncio
async def test_email_exists(db: AsyncSession, test_user):
    """
    ✅ Email kullanımda mı kontrolü
    """
    exists = await crud_user.email_exists(db, test_user.email)
    assert exists is True

    not_exists = await crud_user.email_exists(db, "nonexistent@test.com")
    assert not_exists is False


@pytest.mark.asyncio
async def test_get_admin_count(db: AsyncSession, test_admin):
    """
    ✅ Admin sayısı
    """
    count = await crud_user.get_admin_count(db)

    assert count >= 1  # En az test_admin var


@pytest.mark.asyncio
async def test_get_users_count(db: AsyncSession, test_user, test_admin):
    """
    ✅ Toplam kullanıcı sayısı
    """
    count = await crud_user.get_users_count(db)

    assert count >= 2  # En az 2 kullanıcı var


@pytest.mark.asyncio
async def test_is_admin(db: AsyncSession, test_user, test_admin):
    """
    ✅ Admin kontrolü
    """
    # Admin kullanıcı
    is_admin = await crud_user.is_admin(db, test_admin.id)
    assert is_admin is True

    # Normal kullanıcı
    is_admin = await crud_user.is_admin(db, test_user.id)
    assert is_admin is False


# ============================================================
# EDGE CASES (Sınır Durumları)
# ============================================================

@pytest.mark.asyncio
async def test_create_user_with_special_characters(db: AsyncSession):
    """
    ✅ Özel karakterlerle kullanıcı oluşturma
    """
    user = await crud_user.create_user(
        db=db,
        username="user_123-special",
        email="special+test@example.com",
        full_name="Özel Türkçe İsim",
        hashed_password=get_password_hash("pass123")
    )

    assert user.username == "user_123-special"
    assert user.full_name == "Özel Türkçe İsim"


@pytest.mark.asyncio
async def test_update_user_partial(db: AsyncSession, test_user):
    """
    ✅ Kısmi güncelleme (sadece 1 alan)
    """
    updated = await crud_user.update_user(
        db,
        test_user.id,
        {"full_name": "Only Name Changed"}
    )

    assert updated.full_name == "Only Name Changed"
    assert updated.email == test_user.email  # Değişmedi
    assert updated.username == test_user.username  # Değişmedi


@pytest.mark.asyncio
async def test_get_users_empty_database(db: AsyncSession):
    """
    ✅ Boş database'de liste
    """
    # Not: conftest.py'deki fixtures nedeniyle tamamen boş olmayabilir
    # Bu test gerçek senaryoda çalışabilir
    users = await crud_user.get_users(db, skip=0, limit=10)

    assert isinstance(users, list)


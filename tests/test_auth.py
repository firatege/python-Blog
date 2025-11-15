# tests/test_auth.py
"""
Authentication endpoint tests
"""

import pytest
from httpx import AsyncClient


# ============================================================
# REGISTRATION TESTS
# ============================================================

@pytest.mark.asyncio
async def test_register_success(client: AsyncClient, sample_user_data: dict):
    """
    ✅ Başarılı kullanıcı kaydı testi
    """
    response = await client.post(
        "/v1/auth/register",
        json=sample_user_data
    )

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == sample_user_data["username"]
    assert data["email"] == sample_user_data["email"]
    assert "password" not in data  # Şifre response'da olmamalı
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_register_duplicate_username(client: AsyncClient, test_user):
    """
    ❌ Aynı username ile ikinci kayıt başarısız olmalı
    """
    response = await client.post(
        "/v1/auth/register",
        json={
            "username": test_user.username,  # Zaten var olan username
            "email": "different@example.com",
            "password": "pass123",
            "full_name": "Different User"
        }
    )

    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, test_user):
    """
    ❌ Aynı email ile ikinci kayıt başarısız olmalı
    """
    response = await client.post(
        "/v1/auth/register",
        json={
            "username": "differentuser",
            "email": test_user.email,  # Zaten var olan email
            "password": "pass123",
            "full_name": "Different User"
        }
    )

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_register_invalid_email(client: AsyncClient):
    """
    ❌ Geçersiz email formatı
    """
    response = await client.post(
        "/v1/auth/register",
        json={
            "username": "testuser",
            "email": "invalid-email-format",  # Geçersiz format
            "password": "pass123",
            "full_name": "Test User"
        }
    )

    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_register_short_password(client: AsyncClient):
    """
    ❌ Çok kısa şifre (eğer validation varsa)
    """
    response = await client.post(
        "/v1/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "123",  # Çok kısa
            "full_name": "Test User"
        }
    )

    # Eğer min length validation varsa 422, yoksa 200
    # Projenize göre düzenleyin
    assert response.status_code in [200, 422]


# ============================================================
# LOGIN TESTS
# ============================================================

@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user):
    """
    ✅ Başarılı login testi
    """
    response = await client.post(
        "/v1/auth/login",
        data={  # OAuth2PasswordRequestForm form-data kullanır
            "username": "testuser",
            "password": "testpass123"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str)
    assert len(data["access_token"]) > 20  # Token uzun olmalı


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, test_user):
    """
    ❌ Yanlış şifre ile login
    """
    response = await client.post(
        "/v1/auth/login",
        data={
            "username": "testuser",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401
    assert "incorrect" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """
    ❌ Olmayan kullanıcı ile login
    """
    response = await client.post(
        "/v1/auth/login",
        data={
            "username": "nonexistentuser",
            "password": "password123"
        }
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_empty_credentials(client: AsyncClient):
    """
    ❌ Boş credentials
    """
    response = await client.post(
        "/v1/auth/login",
        data={
            "username": "",
            "password": ""
        }
    )

    assert response.status_code in [401, 422]


# ============================================================
# GET CURRENT USER TESTS (/auth/me)
# ============================================================

@pytest.mark.asyncio
async def test_get_current_user_success(
    client: AsyncClient,
    auth_headers_user: dict,
    test_user
):
    """
    ✅ Token ile mevcut kullanıcı bilgisi alma
    """
    response = await client.get(
        "/v1/auth/me",
        headers=auth_headers_user
    )

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == test_user.username
    assert data["email"] == test_user.email


@pytest.mark.asyncio
async def test_get_current_user_no_token(client: AsyncClient):
    """
    ❌ Token olmadan erişim
    """
    response = await client.get("/v1/auth/me")

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_invalid_token(client: AsyncClient):
    """
    ❌ Geçersiz token
    """
    response = await client.get(
        "/v1/auth/me",
        headers={"Authorization": "Bearer invalid_token_here"}
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_malformed_header(client: AsyncClient):
    """
    ❌ Hatalı Authorization header formatı
    """
    response = await client.get(
        "/v1/auth/me",
        headers={"Authorization": "InvalidFormat"}
    )

    assert response.status_code == 401


# ============================================================
# PASSWORD HASHING TESTS
# ============================================================

@pytest.mark.asyncio
async def test_password_is_hashed(db_session, test_user):
    """
    ✅ Şifrenin hash'lendiğini kontrol et
    """
    from app.crud.user import get_user

    user = await get_user(db_session, test_user.id)

    # Hash'lenmiş şifre plain text ile aynı olmamalı
    assert user.hashed_password != "testpass123"

    # Hash bcrypt formatında olmalı ($2b$ ile başlar)
    assert user.hashed_password.startswith("$2b$")


@pytest.mark.asyncio
async def test_password_verification():
    """
    ✅ Password verification çalışıyor mu
    """
    from app.core.auth import verify_password, get_password_hash

    plain_password = "mypassword123"
    hashed_password = get_password_hash(plain_password)

    # Doğru şifre
    assert verify_password(plain_password, hashed_password) is True

    # Yanlış şifre
    assert verify_password("wrongpassword", hashed_password) is False


# ============================================================
# JWT TOKEN TESTS
# ============================================================

def test_create_access_token():
    """
    ✅ JWT token oluşturma testi
    """
    from app.core.auth import create_access_token

    data = {"sub": "testuser"}
    token = create_access_token(data)

    assert isinstance(token, str)
    assert len(token) > 20

    # JWT formatı: header.payload.signature
    parts = token.split(".")
    assert len(parts) == 3


def test_decode_access_token():
    """
    ✅ JWT token decode testi
    """
    from app.core.auth import create_access_token, decode_access_token

    original_data = {"sub": "testuser", "user_id": 123}
    token = create_access_token(original_data)

    decoded_data = decode_access_token(token)

    assert decoded_data["sub"] == original_data["sub"]
    assert "exp" in decoded_data  # Expiration time eklenmeli


def test_decode_invalid_token():
    """
    ❌ Geçersiz token decode hatası
    """
    from app.core.auth import decode_access_token
    from fastapi import HTTPException

    with pytest.raises(HTTPException) as exc_info:
        decode_access_token("invalid.token.here")

    assert exc_info.value.status_code == 401


def test_decode_expired_token():
    """
    ❌ Süresi dolmuş token (opsiyonel - manuel test gerekir)
    """
    from app.core.auth import create_access_token, decode_access_token
    from datetime import timedelta
    from fastapi import HTTPException
    import time

    # Çok kısa süreli token oluştur
    token = create_access_token(
        data={"sub": "testuser"},
        expires_delta=timedelta(seconds=1)
    )

    # 2 saniye bekle
    time.sleep(2)

    # Token süresi dolduğu için hata vermeli
    with pytest.raises(HTTPException):
        decode_access_token(token)


# ============================================================
# PARAMETRIC TESTS (Birden Fazla Senaryo)
# ============================================================

@pytest.mark.parametrize("username,email,password,expected_status", [
    ("validuser", "valid@example.com", "pass123", 200),
    ("", "valid@example.com", "pass123", 422),  # Boş username
    ("user", "invalid-email", "pass123", 422),  # Geçersiz email
    ("user", "valid@example.com", "", 422),  # Boş password
])
@pytest.mark.asyncio
async def test_register_validation(
    client: AsyncClient,
    username: str,
    email: str,
    password: str,
    expected_status: int
):
    """
    🔄 Farklı input'larla registration validation testi
    """
    response = await client.post(
        "/v1/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password,
            "full_name": "Test User"
        }
    )

    assert response.status_code == expected_status


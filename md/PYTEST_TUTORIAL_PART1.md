# 🧪 PYTEST İLE TEST YAZMA - KAPSAMLI REHBERİ

## 📚 İçindekiler
1. Pytest Nedir?
2. Test Yazma Temelleri
3. Fixtures (Test Hazırlığı)
4. Async Test Yazma
5. Database Test'leri
6. API Endpoint Test'leri
7. Authentication Test'leri
8. Mocking & Patching
9. Test Coverage
10. Best Practices

---

## 1️⃣ Pytest Nedir?

**Pytest**, Python için en popüler test framework'üdür.

### Avantajları:
- ✅ Basit syntax (`assert` kullanımı)
- ✅ Auto-discovery (otomatik test bulma)
- ✅ Fixtures (test hazırlığı)
- ✅ Parametric testing (aynı test, farklı data)
- ✅ Plugin desteği
- ✅ Detaylı hata mesajları

---

## 2️⃣ Test Yazma Temelleri

### Basit Test Örneği:

```python
# test_math.py

def add(a, b):
    return a + b

def test_add():
    """İki sayı toplar"""
    result = add(2, 3)
    assert result == 5  # ✅ Geçer

def test_add_negative():
    """Negatif sayıları toplar"""
    result = add(-1, -1)
    assert result == -2  # ✅ Geçer

def test_add_zero():
    """Sıfır ile toplama"""
    result = add(5, 0)
    assert result == 5  # ✅ Geçer
```

**Çalıştırma:**
```bash
pytest test_math.py
```

---

### Test İsimlendirme Kuralları:

1. Test dosyaları: `test_*.py` veya `*_test.py`
2. Test fonksiyonları: `test_*`
3. Test sınıfları: `Test*`

```python
# ✅ DOĞRU
test_user.py
test_auth.py

def test_create_user():
    pass

class TestUserCRUD:
    def test_get_user(self):
        pass

# ❌ YANLIŞ
user_test_file.py  # "test_" prefix yok
def check_user():  # "test_" prefix yok
```

---

## 3️⃣ Fixtures (Test Hazırlığı)

Fixtures, test'lerden önce çalışan hazırlık fonksiyonlarıdır.

### Basit Fixture:

```python
import pytest

@pytest.fixture
def sample_user():
    """Her test için kullanılabilir örnek kullanıcı"""
    return {
        "username": "john",
        "email": "john@example.com"
    }

def test_user_username(sample_user):
    """Fixture kullanımı"""
    assert sample_user["username"] == "john"

def test_user_email(sample_user):
    """Aynı fixture farklı testte"""
    assert "@" in sample_user["email"]
```

---

### Fixture Scope (Yaşam Süresi):

```python
@pytest.fixture(scope="function")  # Default - her test için yeni
def function_fixture():
    print("Function fixture çalıştı")
    return "data"

@pytest.fixture(scope="class")  # Sınıf başına bir kez
def class_fixture():
    print("Class fixture çalıştı")
    return "data"

@pytest.fixture(scope="module")  # Dosya başına bir kez
def module_fixture():
    print("Module fixture çalıştı")
    return "data"

@pytest.fixture(scope="session")  # Tüm testler için bir kez
def session_fixture():
    print("Session fixture çalıştı")
    return "data"
```

---

### Setup/Teardown (Kurulum/Temizlik):

```python
@pytest.fixture
def database_connection():
    """Database bağlantısı aç, test sonunda kapat"""
    # Setup
    conn = create_connection()
    print("Database açıldı")
    
    yield conn  # Test burada çalışır
    
    # Teardown
    conn.close()
    print("Database kapatıldı")

def test_query(database_connection):
    result = database_connection.execute("SELECT 1")
    assert result == 1
```

---

## 4️⃣ Async Test Yazma

FastAPI async olduğu için, test'ler de async olmalı.

### Kurulum:

```bash
pip install pytest-asyncio
```

### Async Test Örneği:

```python
import pytest
import asyncio

@pytest.mark.asyncio
async def test_async_function():
    """Async fonksiyon testi"""
    result = await some_async_function()
    assert result == "expected"

@pytest.mark.asyncio
async def test_api_call():
    """Async API çağrısı testi"""
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8000/users/1")
        assert response.status_code == 200
```

---

### Async Fixture:

```python
@pytest.fixture
async def async_client():
    """Async HTTP client"""
    async with httpx.AsyncClient() as client:
        yield client

@pytest.mark.asyncio
async def test_with_async_fixture(async_client):
    response = await async_client.get("http://localhost:8000/")
    assert response.status_code == 200
```

---

## 5️⃣ Database Test'leri

### Test Database Oluşturma:

```python
# conftest.py (pytest özel dosya - tüm testler için fixtures)

import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.db.base import Base

TEST_DATABASE_URL = "postgresql+asyncpg://test_user:test_pass@localhost/test_db"

@pytest.fixture(scope="session")
async def test_engine():
    """Test için async database engine"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    
    # Tabloları oluştur
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Test sonunda tabloları sil
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()

@pytest.fixture
async def db_session(test_engine):
    """Her test için yeni database session"""
    async_session = async_sessionmaker(
        test_engine, 
        class_=AsyncSession, 
        expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session
        await session.rollback()  # Test sonunda değişiklikleri geri al
```

---

### Database Test Örneği:

```python
# test_user_crud.py

import pytest
from app.crud.user import create_user, get_user
from app.models.user import UserRole

@pytest.mark.asyncio
async def test_create_user(db_session):
    """Kullanıcı oluşturma testi"""
    # Arrange (Hazırlık)
    username = "testuser"
    email = "test@example.com"
    
    # Act (İşlem)
    user = await create_user(
        db=db_session,
        username=username,
        email=email,
        full_name="Test User",
        hashed_password="hashed123",
        role=UserRole.USER
    )
    
    # Assert (Doğrulama)
    assert user.id is not None
    assert user.username == username
    assert user.email == email
    assert user.role == UserRole.USER

@pytest.mark.asyncio
async def test_get_user(db_session):
    """Kullanıcı getirme testi"""
    # Önce kullanıcı oluştur
    user = await create_user(
        db=db_session,
        username="gettest",
        email="get@test.com",
        full_name="Get Test",
        hashed_password="hash",
        role=UserRole.USER
    )
    
    # Kullanıcıyı getir
    fetched_user = await get_user(db_session, user.id)
    
    # Doğrula
    assert fetched_user is not None
    assert fetched_user.id == user.id
    assert fetched_user.username == "gettest"
```

---

## 6️⃣ API Endpoint Test'leri

### FastAPI TestClient:

```python
# conftest.py

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient
from app.main import app

@pytest.fixture
def client():
    """Sync test client"""
    return TestClient(app)

@pytest.fixture
async def async_client():
    """Async test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
```

---

### Endpoint Test Örneği:

```python
# test_users_endpoint.py

import pytest

@pytest.mark.asyncio
async def test_get_user_by_id(async_client, db_session):
    """GET /users/{id} endpoint testi"""
    # 1. Test kullanıcısı oluştur
    from app.crud.user import create_user
    from app.core.auth import get_password_hash
    
    user = await create_user(
        db=db_session,
        username="endpoint_test",
        email="endpoint@test.com",
        full_name="Endpoint Test",
        hashed_password=get_password_hash("password123")
    )
    
    # 2. API'ye istek at
    response = await async_client.get(f"/api/v1/users/{user.id}")
    
    # 3. Doğrula
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "endpoint_test"
    assert data["email"] == "endpoint@test.com"

@pytest.mark.asyncio
async def test_get_nonexistent_user(async_client):
    """Olmayan kullanıcı 404 döner"""
    response = await async_client.get("/api/v1/users/99999")
    assert response.status_code == 404
```

---

## 7️⃣ Authentication Test'leri

### Token Oluşturma Fixture:

```python
# conftest.py

@pytest.fixture
async def admin_token(db_session):
    """Admin kullanıcı token'ı"""
    from app.crud.user import create_user
    from app.core.auth import create_access_token, get_password_hash
    from app.models.user import UserRole
    
    # Admin kullanıcı oluştur
    admin = await create_user(
        db=db_session,
        username="admin_test",
        email="admin@test.com",
        full_name="Admin Test",
        hashed_password=get_password_hash("admin123"),
        role=UserRole.ADMIN
    )
    
    # Token oluştur
    token = create_access_token(data={"sub": admin.username})
    return token

@pytest.fixture
async def user_token(db_session):
    """Normal kullanıcı token'ı"""
    from app.crud.user import create_user
    from app.core.auth import create_access_token, get_password_hash
    
    user = await create_user(
        db=db_session,
        username="user_test",
        email="user@test.com",
        full_name="User Test",
        hashed_password=get_password_hash("user123")
    )
    
    token = create_access_token(data={"sub": user.username})
    return token
```

---

### Auth Test Örneği:

```python
# test_auth.py

@pytest.mark.asyncio
async def test_login_success(async_client, db_session):
    """Başarılı login testi"""
    # Kullanıcı oluştur
    from app.crud.user import create_user
    from app.core.auth import get_password_hash
    
    await create_user(
        db=db_session,
        username="logintest",
        email="login@test.com",
        full_name="Login Test",
        hashed_password=get_password_hash("password123")
    )
    
    # Login isteği
    response = await async_client.post(
        "/api/v1/auth/login",
        data={
            "username": "logintest",
            "password": "password123"
        }
    )
    
    # Doğrula
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_login_wrong_password(async_client, db_session):
    """Yanlış şifre 401 döner"""
    from app.crud.user import create_user
    from app.core.auth import get_password_hash
    
    await create_user(
        db=db_session,
        username="wrongpass",
        email="wrong@test.com",
        full_name="Wrong Pass",
        hashed_password=get_password_hash("correct_password")
    )
    
    response = await async_client.post(
        "/api/v1/auth/login",
        data={
            "username": "wrongpass",
            "password": "wrong_password"
        }
    )
    
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_protected_endpoint_without_token(async_client):
    """Token olmadan protected endpoint'e erişim"""
    response = await async_client.get("/api/v1/users/me/profile")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_protected_endpoint_with_token(async_client, user_token):
    """Token ile protected endpoint'e erişim"""
    headers = {"Authorization": f"Bearer {user_token}"}
    response = await async_client.get(
        "/api/v1/users/me/profile",
        headers=headers
    )
    assert response.status_code == 200

@pytest.mark.asyncio
async def test_admin_endpoint_with_user_token(async_client, user_token):
    """Normal kullanıcı token ile admin endpoint'e erişim"""
    headers = {"Authorization": f"Bearer {user_token}"}
    response = await async_client.get(
        "/api/v1/users/",
        headers=headers
    )
    assert response.status_code == 403  # Forbidden

@pytest.mark.asyncio
async def test_admin_endpoint_with_admin_token(async_client, admin_token):
    """Admin token ile admin endpoint'e erişim"""
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await async_client.get(
        "/api/v1/users/",
        headers=headers
    )
    assert response.status_code == 200
```

---

## 8️⃣ Parametric Testing (Aynı Test, Farklı Data)

```python
import pytest

@pytest.mark.parametrize("username,email,expected_status", [
    ("user1", "user1@test.com", 200),
    ("user2", "user2@test.com", 200),
    ("", "invalid@test.com", 422),  # Boş username
    ("user3", "invalid-email", 422),  # Geçersiz email
])
@pytest.mark.asyncio
async def test_create_user_variations(
    async_client, 
    db_session, 
    username, 
    email, 
    expected_status
):
    """Farklı input'larla kullanıcı oluşturma testi"""
    response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "password123",
            "full_name": "Test User"
        }
    )
    
    assert response.status_code == expected_status
```

---

## 9️⃣ Test Coverage (Kod Kapsama Oranı)

### Kurulum:

```bash
pip install pytest-cov
```

### Kullanım:

```bash
# Coverage raporu
pytest --cov=app tests/

# HTML raporu
pytest --cov=app --cov-report=html tests/

# Terminal'de detaylı
pytest --cov=app --cov-report=term-missing tests/
```

**Çıktı:**
```
---------- coverage: platform win32, python 3.11.5 -----------
Name                    Stmts   Miss  Cover   Missing
-----------------------------------------------------
app/__init__.py            0      0   100%
app/main.py               15      2    87%   23-24
app/core/auth.py          45      5    89%   67, 89-92
app/crud/user.py          78      3    96%   145-147
-----------------------------------------------------
TOTAL                    138     10    93%
```

---

## 🔟 Best Practices

### 1. **AAA Pattern (Arrange, Act, Assert)**

```python
def test_user_creation():
    # Arrange (Hazırlık)
    username = "test"
    email = "test@test.com"
    
    # Act (İşlem)
    user = create_user(username, email)
    
    # Assert (Doğrulama)
    assert user.username == username
```

---

### 2. **Test İsimleri Açıklayıcı Olmalı**

```python
# ❌ KÖTÜ
def test_1():
    pass

def test_user():
    pass

# ✅ İYİ
def test_create_user_with_valid_data():
    pass

def test_login_fails_with_wrong_password():
    pass

def test_admin_can_delete_any_user():
    pass
```

---

### 3. **Her Test Bağımsız Olmalı**

```python
# ❌ KÖTÜ - Test'ler birbirine bağımlı
def test_create_user():
    global user_id
    user = create_user()
    user_id = user.id

def test_get_user():
    user = get_user(user_id)  # Önceki testten bağımlı!

# ✅ İYİ - Her test kendi setup'ını yapar
@pytest.fixture
def created_user(db_session):
    return create_user(db_session, ...)

def test_create_user(created_user):
    assert created_user.id is not None

def test_get_user(created_user, db_session):
    user = get_user(db_session, created_user.id)
    assert user is not None
```

---

### 4. **Exception Test'leri**

```python
def test_division_by_zero():
    """Exception fırlatma testi"""
    with pytest.raises(ZeroDivisionError):
        result = 10 / 0

def test_user_not_found():
    """Custom exception testi"""
    with pytest.raises(HTTPException) as exc_info:
        raise HTTPException(status_code=404, detail="User not found")
    
    assert exc_info.value.status_code == 404
    assert "not found" in exc_info.value.detail
```

---

### 5. **Markers (Test Etiketleme)**

```python
import pytest

@pytest.mark.slow
def test_big_operation():
    """Yavaş test"""
    pass

@pytest.mark.integration
def test_database_integration():
    """Entegrasyon testi"""
    pass

@pytest.mark.unit
def test_pure_function():
    """Unit test"""
    pass
```

**Çalıştırma:**
```bash
# Sadece slow olmayan testleri çalıştır
pytest -m "not slow"

# Sadece unit testleri
pytest -m unit

# Integration testleri hariç
pytest -m "not integration"
```

---

## 🎯 Proje Yapısı Önerisi

```
tests/
├── conftest.py           # Global fixtures
├── test_auth.py          # Auth test'leri
├── test_users.py         # User endpoint test'leri
├── test_blogs.py         # Blog endpoint test'leri
├── test_crud_user.py     # User CRUD test'leri
├── test_crud_blog.py     # Blog CRUD test'leri
└── test_integration.py   # Entegrasyon test'leri
```

---

**Devamı bir sonraki dosyada...**


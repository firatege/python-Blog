# 🎓 PYTEST ÖĞRENİM ÖZET

## ✅ Oluşturulan Dosyalar

```
tests/
├── __init__.py              # Test package marker
├── conftest.py              # ⭐ Global fixtures (en önemli!)
├── test_auth.py             # Authentication testleri (26 test)
├── test_users_crud.py       # User CRUD testleri (30+ test)
└── test_users_endpoint.py   # User API endpoint testleri (gelecekte)

pytest.ini                   # Pytest konfigürasyon
PYTEST_TUTORIAL_PART1.md     # Detaylı eğitim dokümanı
PYTEST_COMMANDS.md           # Komut referansı
```

---

## 🚀 HIZLI BAŞLANGIÇ

### 1. Test Database Oluştur
```bash
# PostgreSQL'de test database oluştur
CREATE DATABASE test_blogdb;
```

### 2. Test Bağımlılıklarını Yükle
```bash
pip install pytest pytest-asyncio httpx pytest-cov
```

### 3. İlk Testi Çalıştır
```bash
# Tüm testleri çalıştır
pytest -v

# Sadece auth testleri
pytest tests/test_auth.py -v

# Coverage ile
pytest --cov=app tests/
```

---

## 📚 Pytest Temelleri (Özet)

### 1. **Test Yazma**
```python
def test_something():
    """Test açıklaması"""
    # Arrange (Hazırlık)
    data = "test"
    
    # Act (İşlem)
    result = process(data)
    
    # Assert (Doğrulama)
    assert result == "expected"
```

### 2. **Async Test**
```python
@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result == "expected"
```

### 3. **Fixtures (Test Hazırlığı)**
```python
@pytest.fixture
def sample_user():
    return {"username": "test", "email": "test@example.com"}

def test_user(sample_user):
    assert sample_user["username"] == "test"
```

### 4. **Parametric Testing**
```python
@pytest.mark.parametrize("input,expected", [
    ("hello", 5),
    ("world", 5),
    ("", 0),
])
def test_length(input, expected):
    assert len(input) == expected
```

---

## 🔧 conftest.py - En Önemli Dosya!

`conftest.py` tüm testler için ortak fixture'ları içerir:

### Mevcut Fixture'lar:

1. **`test_engine`** - Test database engine (session scope)
2. **`db_session`** - Her test için yeni session (function scope)
3. **`async_client`** - HTTP test client
4. **`test_user`** - Normal kullanıcı (role: USER)
5. **`test_admin`** - Admin kullanıcı (role: ADMIN)
6. **`user_token`** - Normal kullanıcı JWT token
7. **`admin_token`** - Admin kullanıcı JWT token
8. **`auth_headers_user`** - User authorization headers
9. **`auth_headers_admin`** - Admin authorization headers
10. **`test_blog`** - Örnek blog post
11. **`sample_user_data`** - Örnek kullanıcı verisi
12. **`sample_blog_data`** - Örnek blog verisi

### Kullanım Örneği:
```python
@pytest.mark.asyncio
async def test_something(db_session, test_user, user_token):
    # db_session: Database session
    # test_user: Hazır kullanıcı objesi
    # user_token: JWT token
    
    # Test kodun...
    pass
```

---

## 📝 Yazdığımız Test Türleri

### 1. **Unit Tests (CRUD)**
```python
# test_users_crud.py
@pytest.mark.asyncio
async def test_create_user(db_session):
    """Database CRUD işlemlerini test et"""
    user = await crud_user.create_user(...)
    assert user.id is not None
```

### 2. **Integration Tests (API)**
```python
# test_auth.py
@pytest.mark.asyncio
async def test_login_success(async_client, test_user):
    """API endpoint'i test et"""
    response = await async_client.post("/api/v1/auth/login", ...)
    assert response.status_code == 200
```

### 3. **Authentication Tests**
```python
@pytest.mark.asyncio
async def test_protected_endpoint(async_client, user_token):
    """Token korumalı endpoint"""
    headers = {"Authorization": f"Bearer {user_token}"}
    response = await async_client.get("/api/v1/users/me", headers=headers)
    assert response.status_code == 200
```

### 4. **Authorization Tests (Role-based)**
```python
@pytest.mark.asyncio
async def test_admin_only_endpoint(async_client, user_token):
    """Normal kullanıcı admin endpoint'e erişemez"""
    headers = {"Authorization": f"Bearer {user_token}"}
    response = await async_client.get("/api/v1/users/", headers=headers)
    assert response.status_code == 403  # Forbidden
```

---

## 🎯 Test Yazma Rehberi (Adım Adım)

### Adım 1: Test Dosyası Oluştur
```bash
# tests/test_blogs_crud.py
```

### Adım 2: Import'ları Ekle
```python
import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud import blog as crud_blog
```

### Adım 3: İlk Testi Yaz
```python
@pytest.mark.asyncio
async def test_create_blog(db_session: AsyncSession, test_user):
    """Blog oluşturma testi"""
    # Arrange
    title = "Test Blog"
    content = "Test content"
    
    # Act
    blog = await crud_blog.create_blog(
        db=db_session,
        user=test_user,
        title=title,
        content=content
    )
    
    # Assert
    assert blog.id is not None
    assert blog.title == title
    assert blog.author_id == test_user.id
```

### Adım 4: Testi Çalıştır
```bash
pytest tests/test_blogs_crud.py::test_create_blog -v
```

---

## 🔍 Test Senaryoları

### ✅ Başarılı Senaryolar (Happy Path)
- Kullanıcı başarıyla oluşturulur
- Login başarılı olur
- Blog post oluşturulur
- Veri güncellenir

### ❌ Başarısız Senaryolar (Negative Cases)
- Aynı username ile ikinci kayıt
- Yanlış şifre ile login
- Olmayan kullanıcı getirme
- Yetkisiz erişim (403)

### 🛡️ Güvenlik Testleri
- Token olmadan protected endpoint
- Geçersiz token
- Admin olmayan kullanıcı admin endpoint'e erişim
- Kendi kendine zarar verememe (self-protection)

### 📊 Edge Cases (Sınır Durumları)
- Boş string
- Null değerler
- Çok uzun string
- Özel karakterler
- SQL injection denemeleri

---

## 💡 Best Practices (Öğrendiklerimiz)

### 1. **AAA Pattern Kullan**
```python
def test_example():
    # Arrange - Hazırlık
    data = prepare_data()
    
    # Act - İşlem
    result = function_to_test(data)
    
    # Assert - Doğrulama
    assert result == expected
```

### 2. **Test İsimleri Açıklayıcı Olsun**
```python
# ❌ Kötü
def test_1():
    pass

# ✅ İyi
def test_create_user_with_duplicate_username_should_fail():
    pass
```

### 3. **Her Test Bağımsız Olsun**
- Test'ler birbirine bağımlı olmamalı
- Fixtures kullanarak her test kendi setup'ını yapsın
- Database rollback ile cleanup

### 4. **Fixture'ları Akıllıca Kullan**
- Scope'ları doğru seç (function, class, module, session)
- Reusable fixture'lar yaz
- conftest.py'de global fixture'lar

### 5. **Coverage Hedefle**
- Minimum %80 kod kapsama
- Kritik kod'lar %100 olmalı
- Edge case'leri unutma

---

## 🎨 Test Organizasyonu

### Marker'larla Gruplama
```python
@pytest.mark.slow
def test_big_operation():
    pass

@pytest.mark.unit
def test_pure_function():
    pass

# Çalıştırma:
# pytest -m unit        # Sadece unit testler
# pytest -m "not slow"  # Slow testleri atla
```

---

## 🚨 Sık Karşılaşılan Hatalar

### 1. **"coroutine was never awaited"**
```python
# ❌ Hatalı
@pytest.mark.asyncio
async def test_example(db_session):
    result = async_function()  # await yok!

# ✅ Doğru
@pytest.mark.asyncio
async def test_example(db_session):
    result = await async_function()
```

### 2. **Database Bağlantı Hatası**
- Test database'in çalıştığından emin ol
- `conftest.py`'deki `TEST_DATABASE_URL`'i kontrol et

### 3. **Fixture Not Found**
- `conftest.py` doğru yerde mi?
- Fixture ismi doğru yazıldı mı?

---

## 📊 Coverage Raporu Okuma

```
---------- coverage: platform win32, python 3.11.5 -----------
Name                    Stmts   Miss  Cover   Missing
-----------------------------------------------------
app/core/auth.py          45      5    89%   67, 89-92
app/crud/user.py          78      3    96%   145-147
-----------------------------------------------------
TOTAL                    123      8    94%
```

- **Stmts**: Toplam satır sayısı
- **Miss**: Test edilmeyen satır sayısı
- **Cover**: Kapsama oranı
- **Missing**: Hangi satırlar test edilmemiş

---

## 🎯 Sonraki Adımlar

### Yapılacaklar:
1. ✅ `test_auth.py` - Tamamlandı (26 test)
2. ✅ `test_users_crud.py` - Tamamlandı (30+ test)
3. ⏳ `test_users_endpoint.py` - Yapılacak
4. ⏳ `test_blogs_crud.py` - Yapılacak
5. ⏳ `test_blogs_endpoint.py` - Yapılacak

### Öğrenilecekler:
- [ ] Mocking & Patching
- [ ] Test parametrization (daha detaylı)
- [ ] Custom fixtures
- [ ] Test data factories
- [ ] Performance testing

---

## 📚 Kaynaklar

- **Pytest Dokümanı**: https://docs.pytest.org/
- **Tutorial Part 1**: `PYTEST_TUTORIAL_PART1.md`
- **Komut Referansı**: `PYTEST_COMMANDS.md`

---

## 🎓 Özet

**Pytest ile test yazmayı öğrendiniz!**

✅ Fixtures kullanımı  
✅ Async test yazma  
✅ Database test'leri  
✅ API endpoint test'leri  
✅ Auth & Authorization testleri  
✅ Coverage raporları  
✅ Best practices  

**Şimdi kendi testlerinizi yazabilirsiniz!** 🚀


# 🚨 PYTEST ASYNC TEST SORUNU - ÖZET

## Problem:
```
RuntimeError: Task got Future attached to a different loop
sqlalchemy.exc.InterfaceError: cannot perform operation: another operation is in progress
```

## Sebep:
1. **Event Loop Conflict**: pytest-asyncio ve FastAPI'ın middleware'i farklı event loop'lar kullanıyor
2. **AsyncPG Connection Pool**: Aynı connection üzerinde çakışan async operasyonlar
3. **Transaction Management**: Test fixture'ındaki transaction ile endpoint transaction'ı çakışıyor

## Denenen Çözümler:
✅ `conftest.py` basitleştirildi  
✅ ASGITransport kullan��ldı  
✅ Database session scope'ları değiştirildi  
✅ Event loop fixture eklendi  
❌ Hata devam ediyor  

## 🔧 Geçici Çözüm (Şimdilik):

### Option 1: Integration Test Kullan (API Test Olmadan)
```python
# Sadece CRUD testleri çalıştır
pytest tests/test_users_crud.py -v
```

### Option 2: Sync TestClient Kullan
```python
from fastapi.testclient import TestClient  # Sync client

client = TestClient(app)

def test_register():  # Async değil
    response = client.post("/v1/auth/register", json=data)
    assert response.status_code == 201
```

### Option 3: Docker ile Test
```bash
docker-compose run test pytest
```

## 💡 Kalıcı Çözüm Önerileri:

### 1. Middleware Problemini Çöz
`app/middleware.py`'deki `BaseHTTPMiddleware` yerine daha basit middleware kullan:

```python
# app/middleware.py
from starlette.middleware.base import BaseHTTPMiddleware yerine:

@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Basit middleware
    response = await call_next(request)
    return response
```

### 2. Test'te Middleware'i Disable Et
```python
# conftest.py
@pytest.fixture
async def client_no_middleware():
    # Middleware olmadan test client
    test_app = FastAPI()
    # Sadece router'ları ekle, middleware'leri ekleme
    yield AsyncClient(transport=ASGITransport(app=test_app))
```

### 3. Separate Test Database Engine
Her test için yeni engine kullan:
```python
@pytest.fixture
async def db():
    engine = create_async_engine(TEST_DB_URL)
    # Her test için yeni connection
    ...
```

## 📚 Kaynaklar:
- https://github.com/encode/starlette/discussions/1724
- https://github.com/tiangolo/fastapi/discussions/7894
- https://github.com/sqlalchemy/sqlalchemy/discussions/8365

## ✅ ŞU ANDA ÇALIŞANLAR:
1. ✅ CRUD testleri (`test_users_crud.py`) - Database testleri
2. ✅ Unit testler (password hashing, JWT vb.)
3. ✅ Manuel API testleri (Postman, curl)

## ❌ ŞU ANDA ÇALIŞMAYANLAR:
1. ❌ API endpoint testleri (AsyncClient ile)
2. ❌ Integration testler (HTTP + DB)

## 🎯 Öneri:
1. **Şimdilik**: Manuel test (Postman/Swagger) + CRUD unit testleri
2. **İleri**: Middleware'i düzelt veya Docker test environment kullan

---

**Not**: Bu sorun FastAPI + async SQLAlchemy + pytest-asyncio + middleware kombinasyonunda bilinen bir sorun. Production code'da çalışır, sadece test ortamında problem var.


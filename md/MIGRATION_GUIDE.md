# Database Migration Rehberi

## 🚀 Kurulum (İlk Kez)

### 1. Docker PostgreSQL'i Başlat
```bash
docker-compose up -d db
```

### 2. Virtual Environment'ı Aktif Et
```bash
venv\Scripts\activate
```

### 3. İlk Migration'ı Oluştur
```bash
alembic revision --autogenerate -m "Initial migration"
```

### 4. Migration'ı Uygula
```bash
alembic upgrade head
```

---

## 📝 Model Değişikliklerinde

### 1. Model Dosyasını Düzenle
Örnek: `app/models/user.py`

### 2. Yeni Migration Oluştur
```bash
alembic revision --autogenerate -m "Add new field to User"
```

### 3. Migration'ı İncele
```bash
# alembic/versions/ klasöründeki yeni dosyayı kontrol et
```

### 4. Migration'ı Uygula
```bash
alembic upgrade head
```

---

## 🔧 Alembic Komutları

| Komut | Açıklama |
|-------|----------|
| `alembic upgrade head` | Tüm migration'ları uygula |
| `alembic downgrade -1` | Son migration'ı geri al |
| `alembic current` | Şu anki migration versiyonunu göster |
| `alembic history` | Migration geçmişini göster |
| `alembic revision --autogenerate -m "message"` | Yeni migration oluştur |

---

## ⚙️ Nasıl Çalışıyor?

### Windows'tan Migration:
```
Windows (PyCharm/Terminal)
    ↓
DATABASE_URL_LOCAL=postgresql://admin:secret@localhost:5432/blogdb
    ↓
Docker PostgreSQL (Port: 5432)
```

### Docker Container'dan Uygulama:
```
FastAPI Container
    ↓
DATABASE_URL=postgresql://admin:secret@db:5432/blogdb
    ↓
PostgreSQL Container (Internal network: db)
```

---

## ❌ Sorun Giderme

### "could not translate host name 'db'"
✅ `.env` dosyasında `DATABASE_URL_LOCAL` var mı kontrol et

### "Connection refused"
✅ PostgreSQL container çalışıyor mu?
```bash
docker ps | findstr postgres
```

### "Target database is not up to date"
✅ Migration'ları uygula:
```bash
alembic upgrade head
```

---

## 📦 Model Import Hatası

`alembic/env.py` dosyasında tüm modeller import edilmeli:
```python
from app.models import user, blog  # Yeni model eklenince buraya ekle
```


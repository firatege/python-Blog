# ALEMBIC ASYNC FIX - YAPILACAKLAR

## ✅ Düzeltme Yapıldı

`alembic/env.py` dosyası async SQLAlchemy için güncellendi.

### Değişiklikler:
1. ✅ `asyncio` import edildi
2. ✅ `async_engine_from_config` kullanıldı
3. ✅ `run_async_migrations()` fonksiyonu eklendi
4. ✅ `asyncio.run()` ile async wrapper oluşturuldu

---

## 🚀 Şimdi Yapılacaklar

### 1. Eski Migration Dosyalarını Temizle (Opsiyonel)

```bash
# Alembic versions klasöründeki tüm .py dosyalarını sil (manuel)
# C:\Users\firat\Desktop\DataScience\python-todo\alembic\versions\
# 48525e9062d7_initial_migration.py - SİL
# 1e9deac3e40b_initial_migration.py - SİL
```

### 2. Yeni Migration Oluştur

```bash
alembic revision --autogenerate -m "Add user and blog tables with roles"
```

### 3. Migration'ı Uygula

```bash
alembic upgrade head
```

---

## 📋 env.py Değişiklikleri

### Öncesi (Hatalı):
```python
async def run_migrations_online() -> None:
    connectable = engine_from_config(...)  # ❌ Sync engine
    with connectable.connect() as connection:  # ❌ Sync context
        ...

# ❌ Async fonksiyon await edilmeden çağrılıyor
run_migrations_online()
```

### Sonrası (Doğru):
```python
async def run_async_migrations() -> None:
    connectable = async_engine_from_config(...)  # ✅ Async engine
    async with connectable.connect() as connection:  # ✅ Async context
        await connection.run_sync(do_run_migrations)  # ✅ await kullanıldı

def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())  # ✅ Async wrapper

# ✅ Sync fonksiyon çağrılıyor, içinde asyncio.run var
run_migrations_online()
```

---

## 🔍 Hata Açıklaması

**Önceki Hata:**
```
RuntimeWarning: coroutine 'run_migrations_online' was never awaited
```

**Sebep:**
- `run_migrations_online()` async olarak tanımlanmıştı
- Ama dosyanın sonunda `await` kullanılmadan çağrılmıştı
- Alembic CLI sync bir ortamda çalıştığı için async fonksiyonu doğrudan çağıramaz

**Çözüm:**
- Async işlemleri `run_async_migrations()` içine aldık
- `run_migrations_online()` sync wrapper olarak bıraktık
- İçinde `asyncio.run()` ile async fonksiyonu çalıştırdık

---

## ✅ Test Et

```bash
# 1. Docker PostgreSQL çalıştır
docker-compose up -d db

# 2. Migration oluştur
alembic revision --autogenerate -m "Initial tables"

# 3. Uygula
alembic upgrade head

# 4. Kontrol et
alembic current
```

---

## 📝 Ekstra Notlar

### Async SQLAlchemy + Alembic Kullanımı
- ✅ `async_engine_from_config` kullanılmalı
- ✅ `async with` context manager kullanılmalı
- ✅ `connection.run_sync()` ile sync fonksiyon çağrılmalı
- ✅ `asyncio.run()` ile async wrapper oluşturulmalı

### Dikkat Edilmesi Gerekenler
- Alembic CLI sync çalıştığı için doğrudan async fonksiyon çağrılamaz
- `asyncio.run()` wrapper gereklidir
- Migration'lar sync fonksiyon olarak çalışır, sadece engine async

---

**🎉 Artık async migration çalışacak!**


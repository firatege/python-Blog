# 🧪 PYTEST KOMUTLARI - HIZLI REFERANS

## 📌 Temel Komutlar

### Tüm Testleri Çalıştır
```bash
pytest
```

### Belirli Bir Dosyayı Test Et
```bash
pytest tests/test_auth.py
```

### Belirli Bir Test Fonksiyonunu Çalıştır
```bash
pytest tests/test_auth.py::test_login_success
```

### Belirli Bir Test Sınıfını Çalıştır
```bash
pytest tests/test_users_crud.py::TestUserCRUD
```

---

## 🎯 Output ve Detay Seviyeleri

### Detaylı Output (-v)
```bash
pytest -v
```

### Çok Detaylı Output (-vv)
```bash
pytest -vv
```

### Sessiz Mode (-q)
```bash
pytest -q
```

### Print Statement'ları Göster (-s)
```bash
pytest -s
```

### Test İsimleri ile Birlikte (-v -s)
```bash
pytest -v -s
```

---

## 🔍 Test Filtreleme

### İsme Göre Filtreleme (-k)
```bash
# "login" içeren testler
pytest -k login

# "user" içeren testler
pytest -k user

# "create" veya "update" içeren testler
pytest -k "create or update"

# "admin" içermeyen testler
pytest -k "not admin"
```

### Marker'a Göre Filtreleme (-m)
```bash
# Sadece unit testler
pytest -m unit

# Sadece integration testler
pytest -m integration

# Slow testleri atla
pytest -m "not slow"

# Auth testleri
pytest -m auth
```

---

## ⚡ Hızlı Test Çalıştırma

### İlk Hata Veya N Hatada Dur (-x / --maxfail)
```bash
# İlk hatada dur
pytest -x

# 3 hatadan sonra dur
pytest --maxfail=3
```

### Son Başarısız Testleri Çalıştır (--lf)
```bash
pytest --lf
```

### Başarısız Testleri Önce Çalıştır (--ff)
```bash
pytest --ff
```

### Parallel Test Çalıştırma (pytest-xdist gerekli)
```bash
# 4 core ile parallel
pytest -n 4

# Auto (tüm core'ları kullan)
pytest -n auto
```

---

## 📊 Coverage (Kod Kapsama) Raporları

### Coverage ile Çalıştır
```bash
pytest --cov=app tests/
```

### Coverage + Terminal Raporu
```bash
pytest --cov=app --cov-report=term-missing tests/
```

### Coverage + HTML Raporu
```bash
pytest --cov=app --cov-report=html tests/

# HTML raporu açmak için:
# htmlcov/index.html dosyasını tarayıcıda aç
```

### Coverage + XML Raporu (CI/CD için)
```bash
pytest --cov=app --cov-report=xml tests/
```

### Sadece Belirli Modül için Coverage
```bash
pytest --cov=app.crud tests/
pytest --cov=app.api tests/
```

---

## 🐛 Debug ve Troubleshooting

### Test'i Debug Mode'da Çalıştır (--pdb)
```bash
# Hata olduğunda Python debugger'a girer
pytest --pdb
```

### Trace Mode (--trace)
```bash
# Her testte Python debugger başlatır
pytest --trace
```

### Warnings Göster
```bash
pytest -W all
```

### Deprecation Warnings Göster
```bash
pytest -W default
```

---

## 📝 Rapor ve Log

### JUnit XML Raporu (CI/CD için)
```bash
pytest --junit-xml=report.xml
```

### HTML Raporu (pytest-html gerekli)
```bash
pytest --html=report.html --self-contained-html
```

### Detaylı Log
```bash
pytest --log-cli-level=DEBUG
```

### Sadece Test Özeti
```bash
pytest --tb=no
```

---

## ⚙️ Konfigürasyon

### Config Dosyasını Belirt
```bash
pytest -c pytest.ini
```

### Config Dosyası Olmadan
```bash
pytest --no-cov
```

---

## 🎨 Özel Komut Kombinasyonları

### Production-Ready Test Suite
```bash
# Tüm testleri coverage ile, HTML rapor oluştur
pytest --cov=app --cov-report=html --cov-report=term-missing -v
```

### Quick Smoke Test
```bash
# Sadece unit testler, ilk hatada dur
pytest -m unit -x -v
```

### CI/CD Pipeline Test
```bash
# Coverage + XML rapor + JUnit XML
pytest --cov=app --cov-report=xml --junit-xml=junit.xml -v
```

### Debug Başarısız Test
```bash
# Son başarısız testi debugger ile çalıştır
pytest --lf --pdb -v
```

### Belirli Klasördeki Testler
```bash
# Sadece auth testleri
pytest tests/test_auth.py -v

# Sadece CRUD testleri
pytest tests/test_*_crud.py -v
```

---

## 📂 Test Yapısı

```
tests/
├── conftest.py              # Global fixtures
├── test_auth.py             # Auth testleri
├── test_users_crud.py       # User CRUD testleri
├── test_users_endpoint.py   # User API testleri
├── test_blogs_crud.py       # Blog CRUD testleri
└── test_blogs_endpoint.py   # Blog API testleri
```

### Çalıştırma Örnekleri:
```bash
# Tüm auth testleri
pytest tests/test_auth.py -v

# Tüm CRUD testleri
pytest tests/test_*_crud.py -v

# Tüm endpoint testleri
pytest tests/test_*_endpoint.py -v
```

---

## 🚀 Pratik Örnekler

### Örnek 1: Geliştirme Sırasında
```bash
# Değiştirdiğin dosya ile ilgili testleri çalıştır
pytest tests/test_auth.py -v -s

# Başarısız testleri tekrar çalıştır
pytest --lf -v
```

### Örnek 2: Commit Öncesi
```bash
# Tüm testleri hızlıca çalıştır
pytest -x -v

# Coverage'ı kontrol et
pytest --cov=app --cov-report=term-missing
```

### Örnek 3: CI/CD Pipeline
```bash
# Tam test suite + raporlar
pytest \
    --cov=app \
    --cov-report=xml \
    --cov-report=html \
    --junit-xml=junit.xml \
    -v \
    --tb=short
```

### Örnek 4: Sadece Hızlı Testler
```bash
# Slow testleri atla
pytest -m "not slow" -v
```

---

## 💡 Tips & Tricks

### 1. Test İsimlerini Daha Okunabilir Yap
```bash
pytest --verbose --tb=line
```

### 2. Sadece Yeni Eklenen Testleri Çalıştır
```bash
# Git diff kullanarak
pytest $(git diff --name-only | grep test_)
```

### 3. Random Order (test bağımlılığını test et)
```bash
pip install pytest-randomly
pytest --randomly-seed=1234
```

### 4. Test Sürelerini Göster
```bash
pytest --durations=10
```

### 5. En Yavaş 5 Testi Göster
```bash
pytest --durations=5 --durations-min=1.0
```

---

## ⚠️ Önemli Notlar

1. **Test Database**: Testler için ayrı bir database kullanın!
2. **Fixtures**: `conftest.py` dosyasındaki fixture'ları kullanın
3. **Cleanup**: Her test sonunda database rollback yapılır
4. **Async**: `@pytest.mark.asyncio` kullanmayı unutmayın
5. **Coverage**: %80+ hedefleyin

---

## 🎯 En Sık Kullanılan Komutlar

```bash
# Günlük geliştirme
pytest -v

# Hızlı kontrol
pytest -x

# Coverage kontrolü
pytest --cov=app --cov-report=term-missing

# Belirli test dosyası
pytest tests/test_auth.py -v

# Debug mode
pytest --pdb --lf
```

---

**Daha fazla bilgi için:**
```bash
pytest --help
```


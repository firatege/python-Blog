# Blog API - FastAPI Project

## 🚀 Özellikler

✅ **User Authentication & Authorization** (JWT Token)  
✅ **Role-Based Access Control** (Admin & User)  
✅ **Blog CRUD Operations**  
✅ **Async SQLAlchemy ORM** (PostgreSQL)  
✅ **Alembic Migrations**  
✅ **FastAPI Auto Documentation** (Swagger/OpenAPI)  
✅ **Docker Support**

---

## 📁 Proje Yapısı

```
python-todo/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   │           ├── auth.py      # Login, Register
│   │           ├── user.py      # User CRUD
│   │           └── blog.py      # Blog CRUD
│   ├── core/
│   │   ├── auth.py             # JWT & Password hashing
│   │   └── config.py           # Settings
│   ├── crud/
│   │   ├── user.py             # User database işlemleri
│   │   └── blog.py             # Blog database işlemleri
│   ├── db/
│   │   ├── base.py             # Base model
│   │   ├── session.py          # Database session
│   │   └── init_db.py          # Initial setup
│   ├── models/
│   │   ├── user.py             # User SQLAlchemy model
│   │   └── blog.py             # Blog SQLAlchemy model
│   └── schemas/
│       ├── user.py             # User Pydantic schemas
│       └── blog.py             # Blog Pydantic schemas
├── alembic/                    # Database migrations
├── .env                        # Environment variables
├── docker-compose.yml          # Docker setup
├── requirements.txt            # Python dependencies
└── README.md
```

---

## ⚙️ Kurulum

### 1. Virtual Environment Oluştur

```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 2. Bağımlılıkları Yükle

```bash
pip install -r requirements.txt
```

### 3. Environment Variables Ayarla

**ÖNEMLİ:** `.env` dosyası gizli bilgiler içerir, GitHub'a eklenmemelidir!

```bash
# .env.example dosyasını kopyala
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac

# .env dosyasını düzenle ve gerçek değerleri gir:
# - SECRET_KEY: Güçlü bir rastgele string (örn: openssl rand -hex 32)
# - POSTGRES_PASSWORD: Güvenli bir şifre
# - FIRST_SUPERUSER_PASSWORD: İlk admin şifresi
```

### 4. PostgreSQL'i Docker ile Başlat

```bash
docker-compose up -d db
```

### 4. Environment Variables

`.env` dosyasını kontrol edin ve gerekli değerleri girin:

```env
DATABASE_URL_LOCAL=postgresql+asyncpg://admin:secret@localhost:5432/blogdb
SECRET_KEY=your-secret-key-here
FIRST_SUPERUSER_USERNAME=admin
FIRST_SUPERUSER_PASSWORD=admin123
```

### 5. Database Migration

```bash
# Migration oluştur
alembic revision --autogenerate -m "Initial migration"

# Migration'ı uygula
alembic upgrade head
```

### 6. Uygulamayı Çalıştır

```bash
uvicorn app.main:app --reload
```

Uygulama: http://localhost:8000  
API Docs: http://localhost:8000/docs

---

## 🔐 Authentication

### Register (Public)
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "john",
  "email": "john@example.com",
  "password": "pass123",
  "full_name": "John Doe"
}
```

### Login
```http
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=john&password=pass123

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Protected Request
```http
GET /api/v1/users/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 👥 User Roles

### **USER** (Default)
- Blog oluşturabilir
- Kendi bloglarını düzenleyebilir/silebilir
- Diğer kullanıcıların bloglarını okuyabilir

### **ADMIN**
- Tüm kullanıcıları yönetebilir
- Herkesin bloglarını silebilir
- Kullanıcıları admin yapabilir

---

## 📝 API Endpoints

### Auth
- `POST /api/v1/auth/register` - Yeni kullanıcı kaydı
- `POST /api/v1/auth/login` - Login (JWT token al)
- `GET /api/v1/auth/me` - Mevcut kullanıcı bilgisi

### Users (Admin Only)
- `GET /api/v1/users/` - Tüm kullanıcıları listele
- `GET /api/v1/users/{id}` - Kullanıcı detayı
- `POST /api/v1/users/{id}/promote` - Admin yap
- `DELETE /api/v1/users/{id}` - Kullanıcı sil

### Blogs
- `GET /api/v1/blogs/` - Tüm blogları listele
- `POST /api/v1/blogs/` - Blog oluştur (Auth required)
- `GET /api/v1/blogs/{id}` - Blog detayı
- `PUT /api/v1/blogs/{id}` - Blog güncelle (Owner/Admin)
- `DELETE /api/v1/blogs/{id}` - Blog sil (Owner/Admin)
- `GET /api/v1/blogs/search?q=keyword` - Blog ara

---

## 🛠️ Teknolojiler

| Teknoloji | Amaç |
|-----------|------|
| **FastAPI** | Web framework |
| **SQLAlchemy (Async)** | ORM |
| **PostgreSQL** | Database |
| **Alembic** | Database migrations |
| **Pydantic** | Data validation |
| **python-jose** | JWT token |
| **passlib** | Password hashing |
| **asyncpg** | Async PostgreSQL driver |
| **Docker** | Containerization |

---

## 📚 Dokümantasyon

- [ROLE_SYSTEM_GUIDE.md](ROLE_SYSTEM_GUIDE.md) - Role sistemi kullanım kılavuzu
- [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) - Database migration rehberi

---

## 🧪 Test

```bash
pytest tests/
```

---

## 🐳 Docker ile Çalıştırma

```bash
# Tüm servisleri başlat
docker-compose up -d

# Logları izle
docker-compose logs -f

# Durdur
docker-compose down
```

---

## 🔒 Güvenlik

- ✅ JWT token authentication
- ✅ Bcrypt password hashing
- ✅ Role-based access control
- ✅ SQL injection protection (SQLAlchemy ORM)
- ⚠️ **Production'da `SECRET_KEY` değiştirin!**

---

## 📝 TODO

- [ ] Email verification
- [ ] Password reset
- [ ] Refresh tokens
- [ ] Rate limiting
- [ ] Unit tests
- [ ] Blog kategorileri
- [ ] Blog yorumları
- [ ] File upload (blog resimleri)

---

## 👨‍💻 Geliştirici

İletişim: [email@example.com](mailto:email@example.com)

---

## 📄 License

MIT License


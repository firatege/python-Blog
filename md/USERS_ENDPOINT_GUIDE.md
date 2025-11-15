# 👥 USERS ENDPOINT - DETAYLI KULLANIM KILAVUZU

## 📋 Endpoint Özeti

`app/api/v1/endpoints/users.py` - **16 endpoint** içerir

---

## 🔓 PUBLIC ENDPOINTS (Kimlik Doğrulama Gerekmez)

### 1. **GET /users/{user_id}** - Kullanıcı Bilgilerini Getir
```http
GET /api/v1/users/5
```

**Response:**
```json
{
  "id": 5,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "role": "user"
}
```

---

## 🔐 AUTHENTICATED ENDPOINTS (Giriş Yapmış Kullanıcılar)

### 2. **GET /users/me/profile** - Kendi Profilini Görüntüle
```http
GET /api/v1/users/me/profile
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": 1,
  "username": "current_user",
  "email": "user@example.com",
  "full_name": "Current User",
  "is_active": true,
  "role": "user",
  "created_at": "2025-01-15T10:30:00",
  "updated_at": "2025-01-15T10:30:00"
}
```

---

### 3. **PUT /users/me/profile** - Profilini Güncelle
```http
PUT /api/v1/users/me/profile
Authorization: Bearer <token>
Content-Type: application/json

{
  "full_name": "Updated Name",
  "email": "newemail@example.com"
}
```

**Özellikler:**
- ✅ Username benzersizlik kontrolü
- ✅ Email benzersizlik kontrolü
- ✅ Sadece doldurulan alanlar güncellenir

---

### 4. **GET /users/me/blogs** - Kendi Bloglarını Listele
```http
GET /api/v1/users/me/profile
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": 1,
    "title": "My First Blog",
    "content": "...",
    "author_id": 1,
    "created_at": "..."
  }
]
```

---

## 👑 ADMIN ONLY ENDPOINTS (Sadece Adminler)

### 5. **GET /users/** - Tüm Kullanıcıları Listele
```http
GET /api/v1/users/?skip=0&limit=10
Authorization: Bearer <admin_token>
```

**Query Parameters:**
- `skip`: Kaç kayıt atlansın (default: 0)
- `limit`: Max kayıt sayısı (default: 10, max: 100)

---

### 6. **GET /users/role/{role}** - Role Göre Listele
```http
GET /api/v1/users/role/admin
Authorization: Bearer <admin_token>
```

**Parametreler:**
- `role`: `admin` veya `user`

**Response:**
```json
[
  {
    "id": 1,
    "username": "admin",
    "role": "admin",
    ...
  }
]
```

---

### 7. **GET /users/search/?q={keyword}** - Kullanıcı Ara
```http
GET /api/v1/users/search/?q=john&skip=0&limit=10
Authorization: Bearer <admin_token>
```

**Özellikler:**
- `full_name` alanında arama yapar (ILIKE)
- Min 2 karakter gerekli

---

### 8. **PUT /users/{user_id}** - Kullanıcıyı Güncelle (Admin)
```http
PUT /api/v1/users/5
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "username": "new_username",
  "role": "admin",
  "is_active": false
}
```

**Özellikler:**
- ✅ Admin role değiştirebilir
- ✅ is_active ayarlayabilir
- ✅ Benzersizlik kontrolleri

---

### 9. **POST /users/{user_id}/promote** - Admin Yap
```http
POST /api/v1/users/5/promote
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "id": 5,
  "username": "john",
  "role": "admin"  // ✅ ADMIN oldu
}
```

**Kontroller:**
- ❌ Zaten admin ise hata verir
- ✅ Kullanıcı bulunamazsa 404

---

### 10. **POST /users/{user_id}/demote** - Normal Kullanıcı Yap
```http
POST /api/v1/users/5/demote
Authorization: Bearer <admin_token>
```

**Güvenlik:**
- ❌ Kendi kendini demote edemez
- ❌ Zaten normal kullanıcı ise hata

---

### 11. **POST /users/{user_id}/deactivate** - Deaktif Et (Soft Delete)
```http
POST /api/v1/users/5/deactivate
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "id": 5,
  "username": "john",
  "is_active": false  // ✅ Deaktif edildi
}
```

**Güvenlik:**
- ❌ Kendi kendini deaktif edemez

---

### 12. **POST /users/{user_id}/activate** - Aktif Et
```http
POST /api/v1/users/5/activate
Authorization: Bearer <admin_token>
```

---

### 13. **DELETE /users/{user_id}** - Kalıcı Sil (Hard Delete)
```http
DELETE /api/v1/users/5
Authorization: Bearer <admin_token>
```

**⚠️ UYARI:** Bu işlem geri alınamaz!

**Güvenlik:**
- ❌ Kendi kendini silemez

**Response:**
```json
{
  "status": "success",
  "message": "User 'john' (id: 5) has been deleted."
}
```

---

### 14. **GET /users/stats/summary** - Kullanıcı İstatistikleri
```http
GET /api/v1/users/stats/summary
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "total_users": 150,
  "admin_count": 5,
  "regular_users": 145
}
```

---

## 🔒 Güvenlik Özellikleri

### 1. **Role-Based Access Control**
```python
# Normal kullanıcı
@router.get("/me/profile")
async def get_my_profile(current_user: User = Depends(get_current_user)):

# Admin
@router.get("/")
async def list_all_users(admin: User = Depends(get_current_admin_user)):
```

### 2. **Self-Protection (Kendi Kendine Zarar Verememe)**
- ❌ Admin kendi kendini demote edemez
- ❌ Admin kendi kendini silemez
- ❌ Admin kendi kendini deaktif edemez

### 3. **Benzersizlik Kontrolleri**
- ✅ Username benzersiz olmalı
- ✅ Email benzersiz olmalı
- ✅ Güncelleme sırasında başkasının değerini kullanamaz

### 4. **Validation**
- ✅ Email formatı kontrolü (Pydantic EmailStr)
- ✅ Arama terimi min 2 karakter
- ✅ Pagination limit max 100

---

## 📊 Endpoint Kategorileri

| Kategori | Endpoint Sayısı | Auth Gerekli | Admin Gerekli |
|----------|----------------|--------------|---------------|
| Public | 1 | ❌ | ❌ |
| User | 3 | ✅ | ❌ |
| Admin | 10 | ✅ | ✅ |
| Stats | 1 | ✅ | ✅ |
| **TOPLAM** | **15** | - | - |

---

## 🎯 Kullanım Senaryoları

### Senaryo 1: Kullanıcı Kendi Profilini Günceller
```bash
# 1. Login
POST /api/v1/auth/login
→ token alır

# 2. Profil güncelleme
PUT /api/v1/users/me/profile
Headers: Authorization: Bearer <token>
Body: {"full_name": "New Name"}
```

---

### Senaryo 2: Admin Kullanıcı Yönetimi
```bash
# 1. Tüm kullanıcıları listele
GET /api/v1/users/
→ Kullanıcı listesi

# 2. Bir kullanıcıyı admin yap
POST /api/v1/users/5/promote
→ user_id=5 admin olur

# 3. İstatistiklere bak
GET /api/v1/users/stats/summary
→ Admin sayısı arttı
```

---

### Senaryo 3: Kullanıcı Arama ve Filtreleme
```bash
# 1. İsme göre ara
GET /api/v1/users/search/?q=john
→ Full name'de "john" geçen kullanıcılar

# 2. Sadece adminleri listele
GET /api/v1/users/role/admin
→ Tüm adminler

# 3. Pagination ile sayfalama
GET /api/v1/users/?skip=10&limit=10
→ 11-20 arası kullanıcılar (sayfa 2)
```

---

## ⚙️ Dependencies Kullanımı

```python
# app/api/v1/endpoints/users.py

from app.core.auth import (
    get_current_user,        # ✅ Giriş yapmış kullanıcı
    get_current_admin_user   # ✅ Admin kullanıcı
)

from app.db.session import get_db  # ✅ Database session

from app.schemas.user import (
    UserResponse,           # ✅ Basic user info
    UserDetailResponse,     # ✅ Detailed user info
    UserUpdate,            # ✅ User self-update
    UserUpdateAdmin        # ✅ Admin update (role değiştirebilir)
)

from app.crud import user as crud_user  # ✅ CRUD operations
```

---

## 🚀 Eksik Özellikler (Gelecekte Eklenebilir)

- [ ] **Password Change** - Şifre değiştirme endpoint'i
- [ ] **Email Verification** - Email doğrulama
- [ ] **2FA (Two-Factor Auth)** - İki faktörlü kimlik doğrulama
- [ ] **User Activity Log** - Kullanıcı aktivite logu
- [ ] **Bulk Operations** - Toplu kullanıcı işlemleri
- [ ] **Export Users** - CSV/Excel export
- [ ] **Avatar Upload** - Profil resmi yükleme

---

## ✅ Checklist

- [x] Public endpoint (get user by ID)
- [x] User profile (get, update)
- [x] User's own blogs
- [x] Admin: List all users
- [x] Admin: Filter by role
- [x] Admin: Search users
- [x] Admin: Update any user
- [x] Admin: Promote/demote
- [x] Admin: Activate/deactivate
- [x] Admin: Delete user
- [x] Admin: User statistics
- [x] Güvenlik kontrolleri
- [x] Benzersizlik kontrolleri
- [x] Pagination desteği
- [x] Error handling

---

**🎉 Users endpoint'i production-ready!**


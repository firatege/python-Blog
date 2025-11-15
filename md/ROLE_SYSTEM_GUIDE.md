# ROLE SYSTEM USAGE GUIDE

## 1. User Model'de Role Eklendi

```python
from app.models.user import User, UserRole

# UserRole.ADMIN
# UserRole.USER
```

---

## 2. Schemas Güncellendi

### **UserCreate** (Admin tarafından kullanıcı oluşturma)
```python
from app.schemas.user import UserCreate

user_data = UserCreate(
    username="john",
    email="john@example.com",
    password="pass123",
    full_name="John Doe",
    role=UserRole.ADMIN  # Opsiyonel, default: USER
)
```

### **UserRegister** (Public kayıt - sadece USER olarak)
```python
from app.schemas.user import UserRegister

register_data = UserRegister(
    username="jane",
    email="jane@example.com",
    password="pass123"
)
```

### **UserResponse** (Role bilgisi dahil)
```python
{
    "id": 1,
    "username": "john",
    "email": "john@example.com",
    "full_name": "John Doe",
    "is_active": true,
    "role": "admin"
}
```

---

## 3. CRUD Fonksiyonları

### **Kullanıcı Oluşturma (Role ile)**
```python
from app.crud.user import create_user
from app.models.user import UserRole

# Admin kullanıcı oluştur
admin_user = await create_user(
    db=db,
    username="admin",
    email="admin@example.com",
    full_name="Admin User",
    hashed_password=get_password_hash("admin123"),
    role=UserRole.ADMIN
)

# Normal kullanıcı (default: USER)
normal_user = await create_user(
    db=db,
    username="user",
    email="user@example.com",
    full_name="Normal User",
    hashed_password=get_password_hash("user123")
)
```

### **Role'e Göre Kullanıcı Listeleme**
```python
from app.crud.user import get_users_by_role

# Tüm adminleri listele
admins = await get_users_by_role(db, role=UserRole.ADMIN)

# Tüm normal kullanıcıları listele
users = await get_users_by_role(db, role=UserRole.USER)
```

### **Admin Yapma / Normal Kullanıcı Yapma**
```python
from app.crud.user import promote_to_admin, demote_to_user

# Kullanıcıyı admin yap
user = await promote_to_admin(db, user_id=5)

# Admin'i normal kullanıcı yap
user = await demote_to_user(db, user_id=5)
```

### **Admin Kontrolü**
```python
from app.crud.user import is_admin

if await is_admin(db, user_id=1):
    print("Kullanıcı admin!")
```

### **Admin Sayısı**
```python
from app.crud.user import get_admin_count

admin_count = await get_admin_count(db)
print(f"Toplam {admin_count} admin var")
```

---

## 4. Auth Dependencies (Endpoint'lerde Kullanım)

### **Normal Kullanıcı (Giriş Yapmış Herkes)**
```python
from fastapi import APIRouter, Depends
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter()

@router.get("/profile")
async def get_profile(current_user: User = Depends(get_current_user)):
    """Herhangi bir giriş yapmış kullanıcı erişebilir"""
    return {
        "username": current_user.username,
        "role": current_user.role
    }
```

### **Sadece Admin (Admin Permission Gerekli)**
```python
from app.core.auth import get_current_admin_user

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(get_current_admin_user)  # ✅ Sadece adminler
):
    """Sadece admin kullanıcılar bu endpoint'e erişebilir"""
    # Kullanıcıyı sil
    await crud_user.delete_user(db, user_id)
    return {"message": "User deleted"}
```

### **Aktif Kullanıcı**
```python
from app.core.auth import get_current_active_user

@router.post("/blogs/")
async def create_blog(
    blog: BlogCreate,
    current_user: User = Depends(get_current_active_user)  # ✅ Aktif kullanıcı
):
    """Aktif kullanıcılar blog oluşturabilir"""
    ...
```

---

## 5. Endpoint Örnekleri

### **Auth Endpoints**

#### **Register (Herkes)**
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "pass123",
  "full_name": "New User"
}

Response: {
  "id": 1,
  "username": "newuser",
  "email": "newuser@example.com",
  "role": "user"  # Default: user
}
```

#### **Login**
```http
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=admin&password=admin123

Response: {
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

---

### **User Management Endpoints**

#### **List All Users (Admin Only)**
```http
GET /api/v1/users/
Authorization: Bearer eyJ...

Response: [
  {
    "id": 1,
    "username": "admin",
    "role": "admin"
  },
  {
    "id": 2,
    "username": "user1",
    "role": "user"
  }
]
```

#### **Promote User to Admin (Admin Only)**
```http
POST /api/v1/users/{user_id}/promote
Authorization: Bearer eyJ...  (admin token)

Response: {
  "id": 2,
  "username": "user1",
  "role": "admin"  # ✅ Artık admin
}
```

#### **Get Users by Role (Admin Only)**
```http
GET /api/v1/users/role/admin
Authorization: Bearer eyJ...

Response: [
  {"id": 1, "username": "admin", "role": "admin"}
]
```

---

## 6. Migration Sonrası

Yeni `role` kolonu eklendiği için migration oluşturun:

```bash
# Migration oluştur
alembic revision --autogenerate -m "Add role column to user table"

# Migration'ı uygula
alembic upgrade head
```

---

## 7. İlk Admin Kullanıcı Oluşturma

```python
# app/db/init_db.py
from app.core.auth import get_password_hash
from app.crud.user import create_user, username_exists
from app.models.user import UserRole
from app.core.config import settings

async def create_first_superuser(db):
    """İlk admin kullanıcıyı oluştur"""
    if not await username_exists(db, settings.FIRST_SUPERUSER_USERNAME):
        await create_user(
            db=db,
            username=settings.FIRST_SUPERUSER_USERNAME,
            email=settings.FIRST_SUPERUSER_EMAIL,
            full_name="System Administrator",
            hashed_password=get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
            role=UserRole.ADMIN
        )
        print(f"✅ Admin user created: {settings.FIRST_SUPERUSER_USERNAME}")
```

---

## 8. Test Senaryoları

### **Senaryo 1: Normal Kullanıcı Admin Endpoint'e Erişmeye Çalışır**
```python
# Normal user token ile admin endpoint'e istek
headers = {"Authorization": f"Bearer {user_token}"}
response = requests.delete("/api/v1/users/5", headers=headers)

# Response:
# 403 Forbidden
# {"detail": "Not enough permissions. Admin access required."}
```

### **Senaryo 2: Admin Kullanıcı Silme**
```python
# Admin token ile istek
headers = {"Authorization": f"Bearer {admin_token}"}
response = requests.delete("/api/v1/users/5", headers=headers)

# Response:
# 200 OK
# {"message": "User deleted successfully"}
```

---

## Özet

✅ **User model'e `role` kolonu eklendi** (`ADMIN` | `USER`)  
✅ **CRUD fonksiyonları güncellendi** (role bazlı işlemler)  
✅ **Schemas güncellendi** (UserCreate, UserResponse, vb.)  
✅ **Auth dependencies eklendi** (`get_current_admin_user`)  
✅ **Config dosyası oluşturuldu** (settings yönetimi)  
✅ **.env dosyası güncellendi** (JWT settings)

**Sonraki Adım:** Endpoint'leri oluşturun ve test edin!


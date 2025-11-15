"""
Config Test Script
Run: python test_config.py
"""

try:
    from app.core.config import settings

    print("✅ Config yüklendi başarıyla!\n")

    print("=" * 60)
    print("📋 CONFIG ÖZET")
    print("=" * 60)

    print(f"\n🔧 PROJECT:")
    print(f"  - Name: {settings.PROJECT_NAME}")
    print(f"  - Version: {settings.VERSION}")
    print(f"  - Debug: {settings.DEBUG}")

    print(f"\n💾 DATABASE:")
    print(f"  - URL: {settings.DATABASE_URL[:30]}...")
    print(f"  - User: {settings.POSTGRES_USER}")
    print(f"  - DB Name: {settings.POSTGRES_DB}")

    print(f"\n🔐 JWT:")
    print(f"  - Secret: {'*' * 20} (gizli)")
    print(f"  - Algorithm: {settings.JWT_ALGORITHM}")
    print(f"  - Expire: {settings.ACCESS_TOKEN_EXPIRE_MINUTES} min")

    print(f"\n👤 FIRST SUPERUSER:")
    print(f"  - Username: {settings.FIRST_SUPERUSER_USERNAME}")
    print(f"  - Email: {settings.FIRST_SUPERUSER_EMAIL}")
    print(f"  - Password: {'*' * 10} (gizli)")

    print(f"\n🌐 CORS:")
    print(f"  - Origins: {len(settings.BACKEND_CORS_ORIGINS)} URL")
    for origin in settings.BACKEND_CORS_ORIGINS:
        print(f"    - {origin}")

    print(f"\n📄 PAGINATION:")
    print(f"  - Default: {settings.DEFAULT_PAGE_SIZE}")
    print(f"  - Max: {settings.MAX_PAGE_SIZE}")

    print(f"\n📧 EMAIL:")
    if settings.MAIL_USERNAME:
        print(f"  - Server: {settings.MAIL_SERVER}")
        print(f"  - Port: {settings.MAIL_PORT}")
        print(f"  - From: {settings.MAIL_FROM}")
    else:
        print(f"  - ⚠️ Email ayarları yapılmamış (optional)")

    print(f"\n🔴 REDIS:")
    print(f"  - URL: {settings.REDIS_URL}")

    print("\n" + "=" * 60)
    print("✅ TÜM AYARLAR GEÇERLİ!")
    print("=" * 60)

except Exception as e:
    print(f"\n❌ HATA: {e}")
    print("\n⚠️ .env dosyasını kontrol edin!")
    print("   - JWT_SECRET ayarlandı mı?")
    print("   - DATABASE_URL doğru mu?")
    print("   - FIRST_SUPERUSER_PASSWORD var mı?")


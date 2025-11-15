from app.db.session import engine
from app.db.base import Base
from app.models import user, blog  # tüm modeller import edilmeli ki Base.metadata tanısın

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # log
    print("DB INIT COMPLETE")

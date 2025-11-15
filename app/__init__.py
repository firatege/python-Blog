from app.db.session import engine
from app.db.base import Base
from app.models import user, blog  # tüm modeller import edilmeli ki Base.metadata tanısın

def init_db():
    Base.metadata.create_all(bind=engine)

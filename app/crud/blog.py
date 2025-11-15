# app/crud/blog.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, Row, RowMapping
from app.models.blog import Blog
from app.models.user import User
from typing import Any, Optional, Coroutine, Sequence



async def create_blog(
    db: AsyncSession,
    user: User,
    title: str,
    content: str
) -> Blog:
    """Yeni blog oluştur"""
    new_blog = Blog(
        title=title,
        content=content,
        author_id=user.id
    )
    db.add(new_blog)
    await db.commit()
    await db.refresh(new_blog)
    return new_blog


async def get_blog(
    db: AsyncSession,
    blog_id: int
) -> Blog | None:
    """Blog ID'ye göre getir"""
    return await db.get(Blog, blog_id)


async def get_blogs(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100
) -> Sequence[Blog]:
    """Tüm blogları listele"""
    result = await db.execute(
        select(Blog).offset(skip).limit(limit)
    )
    return result.scalars().all()

async def get_blogs_by_user(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 100
) -> Sequence[Blog]:
    """Kullanıcının bloglarını getir"""
    result = await db.execute(
        select(Blog)
        .where(Blog.author_id == user_id)
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


async def get_blogs_by_title_keyword(
    db: AsyncSession,
    keyword: str,
    skip: int = 0,
    limit: int = 100
) -> Sequence[Blog]:
    """Başlıkta anahtar kelime içeren blogları getir"""
    result = await db.execute(  # ✅ await + execute
        select(Blog)
        .where(Blog.title.ilike(f'%{keyword}%'))
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


async def update_blog(
    db: AsyncSession,
    blog_id: int,
    updates: dict[str, Any]
) -> Blog | None:
    """Blog güncelle"""
    db_blog = await get_blog(db, blog_id)
    if not db_blog:
        return None


    for key, value in updates.items():
        setattr(db_blog, key, value)

    await db.commit()
    await db.refresh(db_blog)
    return db_blog


async def delete_blog(
    db: AsyncSession,  # ✅ AsyncSession
    blog_id: int
) -> bool:
    """Blog sil"""
    db_blog = await get_blog(db, blog_id)
    if not db_blog:
        return False

    await db.delete(db_blog)
    await db.commit()
    return True
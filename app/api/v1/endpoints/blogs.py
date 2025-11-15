from datetime import  timedelta
from fastapi import APIRouter, Depends, status,Response
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio.session import AsyncSession

from app.crud.blog import (
get_blog,
create_blog,
delete_blog,
get_blogs_by_user,
get_blogs_by_title_keyword
)
from app.api.deps import (
get_current_user
)


router = APIRouter(
    prefix="/blog",
    tags=["blog"]
)

@router.get("/{blog_id}")
async def get_blog(
    blog_id: int,
):
    """ Get a blog by its ID"""
    blog = await get_blog(blog_id)
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found",
        )
    return blog

@router.post("/")
async def create_blog(
    title: str,
    content: str,
    current_user=Depends(get_current_user)
):
    """ Create a new blog"""
    blog = await create_blog(
        title=title,
        content=content,
        user_id=current_user.id
    )
    return blog

@router.delete("/{blog_id}")
async def delete_blog(
    blog_id: int,
    current_user=Depends(get_current_user)
):
    """ Delete a blog by its ID"""
    blog = await delete_blog(blog_id, current_user.id)
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found or not authorized",
        )
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": "Blog deleted successfully"},
    )

@router.get("/user/{user_id}")
async def get_blogs_by_user(
    user_id: int,
):
    """ Get blogs by user ID"""
    blogs = await get_blogs_by_user(user_id)
    return blogs

@router.get("/search/")
async def get_blogs_by_title_keyword(
    keyword: str,
):
    """ Get blogs by title keyword"""
    blogs = await get_blogs_by_title_keyword(keyword)
    return blogs





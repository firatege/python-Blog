#api router

from fastapi import APIRouter
from app.api.v1.endpoints import auth, blogs, users

api_router = APIRouter()
api_router.include_router(auth.auth_router)
api_router.include_router(blogs.router)
api_router.include_router(users.router)


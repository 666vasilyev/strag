from fastapi import APIRouter
from .v1.posts import router as posts_router
from .v1.comments import router as comments_router
from .v1.accounts import router as vk_accounts_router

api_router = APIRouter(prefix="/api")
api_v1 = APIRouter(prefix="/v1")

api_v1.include_router(posts_router)
api_v1.include_router(comments_router)
api_v1.include_router(vk_accounts_router)

api_router.include_router(api_v1) 

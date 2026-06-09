# api/v1/__init__.py

from .user import router as users_router
from .books import router as books_router
from .news import router as news_router

__all__ = ["users_router", "books_router", "news_router"]
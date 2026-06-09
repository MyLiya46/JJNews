from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite


async def check_news_favorite(
        db: AsyncSession,     
        news_id: int,
        user_id: int
    ):
    statement = select(Favorite).where(Favorite.news_id == news_id, Favorite.user_id == user_id)
    result = await db.execute(statement)
    return result.scalar_one_or_none() is not None


async def add_news_favorite(
        db: AsyncSession,     
        news_id: int,
        user_id: int
    ):
    favorite = Favorite(news_id=news_id, user_id=user_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite

async def remove_news_favorite(
        db: AsyncSession,     
        news_id: int,
        user_id: int
    ):
    statement = delete(Favorite).where(Favorite.news_id == news_id, Favorite.user_id == user_id)
    result = await db.execute(statement)
    await db.commit()
    return result.rowcount > 0



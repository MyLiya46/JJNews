from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update
from cache.news_cache import get_cached_categories, get_cached_news_list, set_cached_categories, set_cached_news_list
from models.news import Category, News

"""
旁路策略改造数据查询操作， 实现缓存
"""
async def get_categories(
        db:AsyncSession, 
        offset:int=0, 
        limit:int=10
    ):
    # 先从缓存中获取数据
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories
    
    # 缓存读取失败， 照常从数据库中读取
    statement = select(Category).offset(offset).limit(limit)
    result = await db.execute(statement)
    cached_categories = result.scalars().all() # ORM 对象结果
    
    # 写入缓存
    if cached_categories:
        cached_categories = jsonable_encoder(cached_categories)
        await set_cached_categories(cached_categories)
    return cached_categories
    # 返回结果
async def get_news_list(
        db:AsyncSession, 
        category_id: int, 
        offset: int = 0, 
        limit: int = 10
    ):
    
    cached_list = await get_cached_news_list(category_id, offset, limit)
    if cached_list:
        return cached_list
    
    statement = select(News).where(News.category_id == category_id).offset(offset).limit(limit)
    result = await db.execute(statement)
    cached_list = result.scalars().all()
    
    if cached_list:
        cached_list = jsonable_encoder(cached_list)
        await set_cached_news_list(category_id, offset, limit, cached_list)
    return cached_list

async def get_news_count(db:AsyncSession, category_id:int):
    # 查询指定分类下的新闻数量
    statement = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(statement)
    return result.scalar_one() # 只能有一个结果，否则报错


async def get_news_detail(db:AsyncSession, news_id:int):
    statement = select(News).where(News.id == news_id)
    result = await db.execute(statement)
    return result.scalar_one_or_none()



async def update_news_views(db: AsyncSession, news_id: int):
    statement = (
        update(News)
        .where(News.id == news_id)
        .values(views=News.views + 1)  # 原子操作，安全
    )
    result = await db.execute(statement)
    await db.commit()
    # 判断是否是否真的命中了数据，是否更新成功，主要是防止有多个入口访问更新结构
    return result.rowcount > 0
    
    
async def get_related_news(
        db:AsyncSession, 
        news_id:int,
        category_id:int,
        limit:int=5
    ):
    statement = (
        select(News)
        .where(News.category_id == category_id and News.id != news_id)
        .order_by(News.views.desc(), 
                  News.publish_time.desc()
        )
        .limit(limit)
    )
    result = await db.execute(statement)
    return result.scalars().all()



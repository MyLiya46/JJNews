from fastapi import APIRouter, HTTPException
from sqlalchemy import null
from curd import news
from curd import news_cache
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from config.db_conf import get_db

from fastapi import Query, Path
# 创建 APIRouter 示例 tags是fastapi docs 组别
router = APIRouter(prefix="/api/news", tags=["news"])


@router.get("/categories")
async def get_categories(skip: int=0, limit: int=100, db: AsyncSession = Depends(get_db)):
    # categories = await news.get_categories(db, skip, limit)
    categories = await news_cache.get_categories(db, skip, limit)
    return {
        "code": 200,
        "message": "success", 
        "data": categories
        }

@router.get("/list")
async def get_news_list(
        category_id: int=Query(default=1, alias="categoryId"), 
        page: int = 1, 
        page_size: int = Query(default=10, alias="pageSize"), 
        db: AsyncSession = Depends(get_db)
    ):
    offset = (page - 1) * page_size
    limit = page_size
    # news_list = await news.get_news_list(db, category_id, offset, limit)
    news_list = await news_cache.get_news_list(db, category_id, offset, limit)
    total = await news.get_news_count(db, category_id)
    hasMore = (offset + len(news_list)) < total
    
    return {
        "code": 200,
        "message": "success", 
        "data": {
            "list": news_list,
            "total": total, 
            "hasMore": hasMore,
        }
    }

@router.get("/detail")
async def get_news_detail(
    news_id: int = Query(..., alias="id"),
    db: AsyncSession = Depends(get_db)
):
    # 获取新闻详情
    news_detail = await news.get_news_detail(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail="新闻不存在")
    
    # 增加浏览量
    views_res = await news.update_news_views(db, news_id)
    if not views_res:
        raise HTTPException(status_code=404, detail="更新浏览量失败，新闻不存在")
    
    # 相关新闻
    related_news = await news.get_related_news(db, news_id, news_detail.category_id, 5)
    related_news_slice = [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time, 
        "categoryId": news_detail.category_id,
        "views": news_detail.views,
    }for news_detail in related_news]
    return {
        "code": 200,
        "message": "success", 
        "data": {
            "id": news_detail.id,
            "title": news_detail.title,
            "content": news_detail.content,
            "image": news_detail.image,
            "author": news_detail.author,
            "publishTime": news_detail.publish_time, 
            "categoryId": news_detail.category_id,
            "views": news_detail.views,
            "relatedNews": related_news_slice,
        }  
    }



from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, HTTPException, Query, status


from config.db_conf import get_db
from curd import favorite
from models.users import User
from schemas.favorite import FavoriteAddRequest, FavoriteCheckResponse
from utils.auth import get_current_user
from utils.response import success_response

router = APIRouter(prefix="/api/favorite", tags=["favorite"])


@router.get("/check")
async def check_favorite(
        news_id: int = Query(..., alias="newsId"),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
    
    is_favorite = await favorite.check_news_favorite(db, news_id, current_user.id)
    
    return success_response(
        message="检查成功", 
        data=FavoriteCheckResponse(isFavorite=is_favorite)
        )
    
    
    
@router.post("/add")
async def add_favorite(
        data: int = FavoriteAddRequest,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ):
    result = await favorite.add_news_favorite(db, data.news_id, current_user.id)
    
    return success_response(
        message="检查成功", 
        data=result
        )
    
    
    
@router.delete("/remove")
async def remove_favorite(
        news_id: int = Query(..., alias="newsId"),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ):
    result = await favorite.remove_news_favorite(db, news_id, current_user.id)
    if not result:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="收藏不存在")
    return success_response(
        message="检查成功", 
        data=result
        )
    
@router.get("/list")
async def get_favorite_list(
        page: int = Query(1, alias="page"),
        page_size: int = Query(10, alias="pageSize"),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ):
    pass
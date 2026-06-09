from fastapi import APIRouter

# 创建 APIRouter 示例 tags是fastapi docs 组别
router = APIRouter(prefix="/api/books", tags=["books"])


@router.get("/categories")
async def get_categories():
    return {"message": "Hello world"}



from sqlalchemy.ext.asyncio import AsyncSession

from fastapi import Depends, HTTPException, Header

from config.db_conf import get_db
from curd import users

async def get_current_user(
    authorization: str = Header(default="", alias="Authorization"), 
    db: AsyncSession = Depends(get_db)
    ):
    
    token = authorization
    # token = authorization.split(" ")[1]
    # 另一种写法
    # token = authorization.replace("Bearer ", "")
    user = await users.get_user_by_token(db, token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user

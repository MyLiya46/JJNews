from datetime import datetime, timedelta
import uuid
from fastapi import security
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update, insert
from models.users import User, UserToken
from schemas.users import UserSchema, UserUpdateInfo, UserUpdatePassword

from utils.security import get_hashed_password, verify_password
async def check_user_exists(db: AsyncSession, username: str):
    
    statement = select(User).where(User.username == username)
    result = await db.execute(statement)
    return result.scalars().all()

async def get_user_by_id(db: AsyncSession, user_id: int):
    statement = select(User).where(User.id == user_id)
    result = await db.execute(statement)
    return result.scalar_one_or_none()


async def get_user_by_username(db: AsyncSession, username:str):
    statement = select(User).where(User.username == username)
    result = await db.execute(statement)
    # test exception handler
    # result = await db.execute("statement")
    return result.scalar_one_or_none()


async def create_user(
        db: AsyncSession, 
        user_data: UserSchema, 
    ):
    hashed_password = get_hashed_password(user_data.password)
    
    # ORM方式
    user = User(
        username=user_data.username,
        password=hashed_password,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user) # 从数据库获取最新数据
    return user

    # Core SQL方式
    # statement = insert(User).values(
    #     username=user_data.username,
    #     password=hashed_password,
    # )
    # result = await db.execute(statement)
    # return result.scalar_one_or_none()
    
    
async def create_token(
    db: AsyncSession, 
    user_id: int, 
):
    token = str(uuid.uuid4())
    expires_at=datetime.now() + timedelta(days=7),

    statement = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(statement)
    user_token = result.scalar_one_or_none()
    
    if user_token:
        # 当前用户是有令牌的, 就应该更新令牌, 令牌过期时间又刷满, 其余内容不变
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at,
        )
        db.add(user_token)
        await db.commit()
        
    return token
        
async def authenticate_user(db: AsyncSession, username: str, password: str):
    user = await get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.password):
        return None
    
    return user # ORM对象


async def get_user_by_token(db: AsyncSession, token: str):
    statement = select(UserToken).where(UserToken.token == token)
    result = await db.execute(statement)

    db_token = result.scalar_one_or_none()
    
    if not db_token or db_token.expires_at < datetime.now():
        return None
    
    statement = select(User).where(User.id == db_token.user_id)
    result = await db.execute(statement)
    return result.scalar_one_or_none()


async def update_user_info(
    db: AsyncSession, 
    user_id: int, 
    user_data: UserUpdateInfo
    ):
    statement = (
        update(User)
        .where(User.id == user_id)
        .values(**user_data.model_dump(
            exclude_unset=True, 
            exclude_none=True
        ))
        # pydantic 校验数据, 解包， 得到字典, 没有设置值的不更新
    )
    result = await db.execute(statement)
    await db.commit()
    if result.rowcount == 0:
        raise Exception("更新失败")
    return await get_user_by_id(db, user_id) 
    
    
async def update_user_password(
    db: AsyncSession, 
    user: User, 
    password_data: UserUpdatePassword
    ):
    if not verify_password(password_data.old_password, user.password):
        raise Exception("密码格式错误")
    
    hashed_new_password = get_hashed_password(password_data.new_password)

    user.password = hashed_new_password
    db.add(user)
    # 规避session过期或关闭导致的不能提交的问题
    await db.commit()
    await db.refresh(user)
    return True

    # statement = (
    #     update(User)
    #     .where(User.id == user.id)
    #     .values(password = hashed_new_password)
    #     # pydantic 校验数据, 解包， 得到字典, 没有设置值的不更新
    # )
    # result = await db.execute(statement)
    # await db.commit()
    # if result.rowcount == 0:
    #     raise Exception("更新失败")
    # return True
    
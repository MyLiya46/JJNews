from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_conf import get_db
from curd import users
from models.users import User
from schemas.users import UserAuthResponse, UserInfoResponse, UserSchema, UserUpdateInfo, UserUpdatePassword
from utils.auth import get_current_user
from utils.response import success_response
# 创建 APIRouter 示例 tags是fastapi docs 组别
router = APIRouter(prefix="/api/user", tags=["users"])

@router.post("/register")
async def user_register(user_data: UserSchema, db: AsyncSession = Depends(get_db)):
    # 创建用户
    # 检查用户是否存在
    # username = await users.check_user_exists(db, user_data.username)
    existing_user = await users.get_user_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已存在")
    user  = await users.create_user(db, user_data)
    # 生成令牌
    token = await users.create_token(db, user.id)
    
    # 响应结果
    # return {
    #     "code": 200,
    #     "message": "注册成功",
    #     "data": {
    #         "token": token,
    #         "userInfo": {
    #             "id": user.id,
    #             "username": user.username,
    #             "bio": user.bio,
    #             "avatar": user.avatar
    #         }
    #     }
    # }
    # 封装响应结果
    return success_response(
        message="注册成功",
        data=UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    )
    

@router.post("/login")
async def user_login(user_data: UserSchema, db: AsyncSession = Depends(get_db)):
    # 检查用户是否存在
    # username = await users.check_user_exists(db, user_data.username)
    user = await users.authenticate_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户不存在或密码不正确")
    # 生成令牌
    token = await users.create_token(db, user.id)
    return success_response(
        message="登录成功",
        data=UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    )


@router.get("/info")
async def get_user_info(user: User = Depends(get_current_user)):
    return success_response(
        message="登录成功",
        data = UserInfoResponse.model_validate(user)
    )


@router.put("/update")
async def update_user_info(
        user_data: UserUpdateInfo, 
        db: AsyncSession = Depends(get_db), 
        current_user: User = Depends(get_current_user)
    ):
    user_updated = await users.update_user_info(db, current_user.id, user_data)
    
    return success_response(
        message="登录成功",
        data = UserInfoResponse.model_validate(user_updated)
    )

@router.put("/password")
async def update_user_password(
        password_data: UserUpdatePassword, 
        db: AsyncSession = Depends(get_db), 
        current_user: User = Depends(get_current_user)
    ):
    is_changed = await users.update_user_password(db, current_user, password_data)
    if not is_changed:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="密码未修改")
    
    return success_response(
        message="修改密码成功",
    )


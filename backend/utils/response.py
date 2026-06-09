


from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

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

def success_response(message: str="success", data=None):
    """
    封装响应结果
    """
    content = {
        "code": 200,
        "message": message,
        "data": data
    }
    
    return JSONResponse(content=jsonable_encoder(content))

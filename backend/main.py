import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from utils.exception_handler import register_exception_handlers
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="JJNews API")

# -------------------------- CORS配置修正 --------------------------
origins = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    # "http://服务器公网IP:8000",  # 部署到服务器时添加
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # 生产环境使用具体域名
    allow_credentials=True,
    # allow_origins=["*"],  # 仅开发环境临时使用，且此时需将allow_credentials设为False
    # allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------- 挂载API路由 --------------------------
from api import news, user, favorite, books
app.include_router(news.router)
app.include_router(user.router)
app.include_router(favorite.router)

# 注册异常处理
register_exception_handlers(app)



# -------------------------- 托管Vue前端静态资源 --------------------------
dist_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dist")

# html=True参数已经包含了：
# 1. 自动返回index.html作为根路径
# 2. 自动处理Vue单页应用的路由刷新问题
app.mount(
    "/assets", 
    StaticFiles(directory=os.path.join(dist_dir, "assets")), 
    name="assets"
)  
# 2. 定义根路径返回index.html
@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(dist_dir, "index.html"))

@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    return FileResponse(os.path.join(dist_dir, "index.html"))
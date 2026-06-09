from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


# 1. 创建异步引擎

# url = database_type+driver://username:password@host:port/database_name?charset=utf8
ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/news_app?charset=utf8mb4"

async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,      # 输出sql日志
    pool_size=10,   # 设置连接池活跃的连接数
    max_overflow=20 # 连接池最大溢出数量
)

# 2. 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# 3. 依赖项， 用于获取数据库会话，依赖项就是函数封装，每次增删改查的操作都需要连接数据库，是重复的操作
async def get_db():
    # 打开数据库连接，获取数据库会话，提交事务，关闭数据库连接
    async with AsyncSessionLocal() as session: 
        try:
            # 暂停函数，返回数据库会话由路由处理函数，等待数据库操作完成，然后继续执行后续代码
            yield session 
            # 路由用完数据化后返回到此处，提交事务
            await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()


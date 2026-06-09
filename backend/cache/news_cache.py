# 新闻相关的缓存方法：新闻分类的读取和写入

from typing import Dict, Any, List, Optional
from config.cache_conf import get_cache, get_json_cache, set_cache

"""
在redis基本缓存操作的基础上再进行封装， 为news特供
这里要与config.cache_conf.py中的缓存配置保持一致
要与curd.news_cache中协作
"""
CATEGORIES_CACHE_KEY = "news:categories"

async def get_cached_categories():
    """ 获取新闻分类缓存 """
    return await get_json_cache(CATEGORIES_CACHE_KEY)

# 分类、配置 7200 列表 600 详情 1800 验证码 120 数据越稳定，缓存时间越长
# 避免所有缓存同时过期， 避免缓存雪崩
async def set_cached_categories(data: List[Dict[str, Any]], expire: int = 7200):
    """ 设置新闻分类缓存 """
    return await set_cache(CATEGORIES_CACHE_KEY, data, expire)

async def get_cached_categories():
    """ 获取新闻分类缓存 """
    return await get_json_cache(CATEGORIES_CACHE_KEY)

NEWS_LIST_PREFIX = "news:list:"

async def set_cached_news_list(category_id: Optional[int], offset: int, limit: int, data: List[Dict[str, Any]], expire: int = 600):
    """ 设置新闻指定分类下的列表缓存 """
    # 拼接缓存key = prefix:category_id:offset:limit
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_PREFIX}:{category_part}:{offset}:{limit}"
    return await set_cache(key, data, expire)


async def get_cached_news_list(category_id: Optional[int], offset: int, limit: int):
    """ 获取新闻指定分类下的列表缓存 """
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_PREFIX}:{category_part}:{offset}:{limit}"
    return await get_json_cache(key)
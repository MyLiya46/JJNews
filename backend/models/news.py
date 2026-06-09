from typing import Optional
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from datetime import datetime

# Mapped就是将python的类映射为sqlalchemy的类

class Base(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.now, 
        comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=datetime.now, 
        onupdate=datetime.now, 
        comment="更新时间"
    )
    
# 创建分类表,这里实际对应的就是数据库里面的具体的表了
class Category(Base):
    __tablename__ = "news_category"
    
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True, 
        autoincrement=True
    )
    name: Mapped[str] = mapped_column(
        String(50), 
        unique=True, 
        nullable=False, 
        comment="分类名称"
    )
    sort_order: Mapped[int] = mapped_column(
        Integer, 
        default=0, 
        nullable=False, 
        comment="分类描述"
    )
    
    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name}, sort_order={self.sort_order})>"
    
# Base类也是自己写的，所以就是都从 DeclarativeBase 开始自己定义字段，每个都是Mapped[python基类] = mapped_column(数据库熟悉，主键，自增这些)


class News(Base):
    __tablename__ = "news"

    # 创建索引：提升查询速度 → 添加目录
    __table_args__ = (
        # 创建索引：索引名，字段名
        Index('fk_news_category_idx', 'category_id'),  # 高频查询场景
        Index('idx_publish_time', 'publish_time')  # 按发布时间排序
    )
    # Optional 表示可选字段，可以赋None
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="新闻ID")
    title: Mapped[str] = mapped_column(String(255), nullable=False, comment="新闻标题")
    description: Mapped[Optional[str]] = mapped_column(String(500), comment="新闻简介")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="新闻内容")
    image: Mapped[Optional[str]] = mapped_column(String(255), comment="封面图片URL")
    author: Mapped[Optional[str]] = mapped_column(String(50), comment="作者")
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey('news_category.id'), nullable=False, comment="分类ID")
    views: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="浏览量")
    publish_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="发布时间")

    def __repr__(self):
        return f"<News(id={self.id}, title='{self.title}', views={self.views})>"

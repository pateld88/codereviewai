from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    repo = Column(String, nullable=False, index=True)
    pr_number = Column(Integer, nullable=False)
    commit_sha = Column(String, nullable=False)
    comment_count = Column(Integer, default=0)
    comments = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

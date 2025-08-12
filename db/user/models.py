from sqlalchemy import Column, String, Integer, BigInteger
from sqlalchemy.dialects.postgresql import  ARRAY
from db.db import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=True)
    tg_id = Column(BigInteger, unique=True, nullable=True)
    showed_news = Column(ARRAY(Integer))
    is_admin = Column(String, default="False")
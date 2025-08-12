from sqlalchemy import Column, String, Integer
from sqlalchemy.dialects.postgresql import  ARRAY
from db.db import Base

class newsData(Base):
    __tablename__ = "news_data"
    
    id = Column(Integer, primary_key=True, index=True)
    news_names = Column(String)
    news = Column(String, nullable=False)
    image_url = Column(String)
    date = Column(String)
    likes = Column(ARRAY(Integer), default=[])
    dislikes = Column(ARRAY(Integer), default=[])
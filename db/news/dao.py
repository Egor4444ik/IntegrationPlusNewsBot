from db.dao.base import BaseDAO
from db.news.models import newsData

class newsDataDAO(BaseDAO):
    model = newsData

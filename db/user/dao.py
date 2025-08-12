from db.dao.base import BaseDAO
from db.user.models import User

class UserDAO(BaseDAO):
    model = User
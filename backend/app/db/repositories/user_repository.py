from typing import Optional
from ...models.database import UserORM

class UserRepository:
    def __init__(self, db):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[UserORM]:
        return self.db.query(UserORM).filter(UserORM.id == user_id).first()

    def create(self, user: dict) -> UserORM:
        db_user = UserORM(**user)
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

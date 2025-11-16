from ...models.database import Base

class ChatRepository:
    def __init__(self, db):
        self.db = db

    def save_message(self, user_id: int, message: str, reply: str):
        # placeholder: implement persistence
        return True

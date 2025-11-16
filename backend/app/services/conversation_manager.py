from typing import List

class ConversationManager:
    def __init__(self):
        self.history = []

    def add_user_message(self, user_id: str, message: str):
        self.history.append({"user": user_id, "message": message})

    def get_recent(self, limit: int = 10) -> List[dict]:
        return self.history[-limit:]

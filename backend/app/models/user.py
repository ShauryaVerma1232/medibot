from pydantic import BaseModel
from typing import Optional

class User(BaseModel):
    id: Optional[int]
    email: str
    full_name: Optional[str] = None
    is_active: bool = True

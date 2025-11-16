from pydantic import BaseModel
from typing import List, Optional

class Symptom(BaseModel):
    name: str
    severity: Optional[int] = 1
    duration_days: Optional[int] = 0

class SymptomList(BaseModel):
    symptoms: List[Symptom]

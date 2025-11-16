"""
Pydantic models for chat and symptom data
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
import uuid

class ChatMessage(BaseModel):
    """Chat message model"""
    message: str = Field(..., min_length=1, max_length=5000, description="User's medical query")
    session_id: Optional[str] = Field(None, description="Optional session ID for conversation continuity")
    
    @validator('session_id')
    def validate_session_id(cls, v):
        """Validate session ID format if provided"""
        if v is not None and v != "":
            # Check if it's a valid UUID format
            try:
                uuid.UUID(v)
            except ValueError:
                # If not valid UUID, return None to create new session
                return None
        return v

class ChatResponse(BaseModel):
    """Chat response model"""
    response: str
    is_emergency: bool = False
    session_id: str
    conversation_turn: int = 1
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class SymptomData(BaseModel):
    """Structured symptom data"""
    primary_symptoms: List[str] = Field(..., min_items=1)
    duration: Optional[str] = None
    severity: Optional[int] = Field(None, ge=1, le=10)
    secondary_symptoms: Optional[List[str]] = []
    allergies: Optional[List[str]] = []
    medications: Optional[List[str]] = []
    medical_history: Optional[str] = None
    age: Optional[int] = Field(None, ge=1, le=120)
    gender: Optional[str] = None

class SymptomAnalysisRequest(BaseModel):
    """Request for symptom analysis"""
    symptoms: SymptomData

class SymptomAnalysisResponse(BaseModel):
    """Response from symptom analysis"""
    analysis: str
    possible_conditions: Optional[List[str]] = []
    recommendations: Optional[List[str]] = []
    urgency_level: str = "routine"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class SessionInfo(BaseModel):
    """Session information"""
    session_id: str
    created_at: datetime
    last_activity: datetime
    message_count: int
    is_active: bool = True

class ClearSessionRequest(BaseModel):
    """Request to clear a session"""
    session_id: str

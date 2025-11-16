"""
Chat API endpoints with secure session management
"""
from fastapi import APIRouter, HTTPException, Depends
from app.models.chat import (
    ChatMessage, 
    ChatResponse,
    SymptomAnalysisRequest,
    SymptomAnalysisResponse,
    SessionInfo,
    ClearSessionRequest
)
from app.services.gemini_service import gemini_service
import uuid
from datetime import datetime

router = APIRouter()

@router.post("/message", response_model=ChatResponse)
async def send_chat_message(message: ChatMessage):
    """
    Send a chat message and get AI response with conversation context
    """
    try:
        # Detect if emergency keywords present
        is_emergency = gemini_service.detect_emergency(message.message)
        
        # Send to Gemini (it will handle emergency cases with full protocol)
        result = await gemini_service.send_message(
            message.message,
            session_id=message.session_id
        )
        
        # The AI's response will include emergency protocol if needed
        return ChatResponse(
            response=result["response"],
            is_emergency=is_emergency,  # Flag it but don't override response
            session_id=result["session_id"],
            conversation_turn=result.get("conversation_turns", 1)
        )
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process message: {str(e)}")


@router.post("/analyze-symptoms", response_model=SymptomAnalysisResponse)
async def analyze_symptoms(request: SymptomAnalysisRequest):
    """
    Analyze structured symptom data
    
    Provide detailed information about:
    - Primary symptoms
    - Duration and severity
    - Secondary symptoms
    - Known allergies
    - Current medications
    - Medical history
    """
    try:
        patient_data = {
            "symptoms": request.symptoms.primary_symptoms,
            "duration": request.symptoms.duration,
            "severity": request.symptoms.severity,
            "secondary_symptoms": request.symptoms.secondary_symptoms,
            "allergies": request.symptoms.allergies,
            "medications": request.symptoms.medications,
            "medical_history": request.symptoms.medical_history,
            "age": request.symptoms.age,
            "gender": request.symptoms.gender
        }
        
        analysis = await gemini_service.analyze_symptoms(patient_data)
        
        # Determine urgency
        urgency = "routine"
        if any(gemini_service.detect_emergency(symptom) for symptom in request.symptoms.primary_symptoms):
            urgency = "emergency"
        elif request.symptoms.severity and request.symptoms.severity >= 8:
            urgency = "urgent"
        elif request.symptoms.severity and request.symptoms.severity >= 6:
            urgency = "soon"
        
        return SymptomAnalysisResponse(
            analysis=analysis,
            urgency_level=urgency
        )
        
    except Exception as e:
        print(f"Error analyzing symptoms: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze symptoms")

@router.get("/session/{session_id}/history")
async def get_session_history(session_id: str):
    """
    Get conversation history for a session
    
    Returns all messages exchanged in this session
    """
    try:
        # Validate UUID format
        uuid.UUID(session_id)
        
        history = gemini_service.get_session_history(session_id)
        
        if not history:
            raise HTTPException(status_code=404, detail="Session not found or expired")
        
        return {
            "session_id": session_id,
            "message_count": len(history),
            "history": history
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    except Exception as e:
        print(f"Error getting session history: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve session history")

@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """
    Clear/delete a conversation session
    
    Use this to end a conversation and clear the history
    """
    try:
        # Validate UUID format
        uuid.UUID(session_id)
        
        success = gemini_service.clear_session(session_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "message": "Session cleared successfully",
            "session_id": session_id
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    except Exception as e:
        print(f"Error clearing session: {e}")
        raise HTTPException(status_code=500, detail="Failed to clear session")

@router.get("/health")
async def health_check():
    """Health check endpoint for chat service"""
    return {"status": "healthy", "service": "chat"}

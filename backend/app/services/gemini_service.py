"""
Google Gemini API integration service with conversation history
"""
import google.generativeai as genai
from typing import Optional, Dict, Any, List
from app.config import settings
from app.utils.prompts import MEDICAL_ASSISTANT_PROMPT, SYMPTOM_ANALYSIS_PROMPT

class GeminiService:
    """Service for interacting with Google Gemini API with conversation memory"""
    
    def __init__(self):
        """Initialize Gemini with API key"""
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Configure the model
        self.model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            generation_config={
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40,
                "max_output_tokens": 2048,
            },
            system_instruction=MEDICAL_ASSISTANT_PROMPT  # System prompt for medical context
        )
        
        # Store active chat sessions by session_id
        self.chat_sessions = {}
        
    def get_or_create_chat(self, session_id: Optional[str] = None) -> tuple:
        """
        Get existing chat session or create new one
        Returns: (chat_session, session_id, is_new)
        """
        import uuid
        
        if session_id and session_id in self.chat_sessions:
            # Return existing session
            return self.chat_sessions[session_id], session_id, False
        
        # Create new session
        new_session_id = session_id or str(uuid.uuid4())
        chat_session = self.model.start_chat(history=[])
        self.chat_sessions[new_session_id] = chat_session
        
        return chat_session, new_session_id, True
    
    async def send_message(self, message: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Send a message to Gemini and get response with conversation context
        
        Args:
            message: User message
            session_id: Optional session ID for conversation continuity
            
        Returns:
            Dict with response, session_id, and conversation context
        """
        try:
            # Get or create chat session
            chat, session_id, is_new = self.get_or_create_chat(session_id)
            
            # Send message with conversation history maintained
            response = chat.send_message(message)
            
            # Get conversation history
            history_summary = self._get_conversation_summary(chat)
            
            return {
                "response": response.text,
                "session_id": session_id,
                "is_new_session": is_new,
                "conversation_turns": len(chat.history) // 2,  # Divide by 2 for user/assistant pairs
                "history_summary": history_summary
            }
            
        except Exception as e:
            print(f"Error sending message to Gemini: {e}")
            return {
                "response": "I apologize, but I'm having trouble processing your request right now. Please try again.",
                "session_id": session_id,
                "error": str(e)
            }
    
    def _get_conversation_summary(self, chat) -> List[Dict[str, str]]:
        """Get summary of conversation history"""
        summary = []
        for i, message in enumerate(chat.history[-6:]):  # Last 3 turns (6 messages)
            summary.append({
                "role": message.role,
                "content": message.parts[0].text[:100] + "..." if len(message.parts[0].text) > 100 else message.parts[0].text
            })
        return summary
    
    async def send_multimodal_message(
        self, 
        message: str, 
        images: List[Any] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send multimodal message (text + images) to Gemini
        
        Args:
            message: User text message
            images: List of PIL Images or image bytes
            session_id: Optional session ID
            
        Returns:
            Response with image analysis
        """
        try:
            chat, session_id, is_new = self.get_or_create_chat(session_id)
            
            # Prepare multimodal content
            content_parts = []
            
            # Add images first (if provided)
            if images:
                for img in images:
                    content_parts.append(img)
            
            # Add text message
            content_parts.append(message)
            
            # Send multimodal message
            response = chat.send_message(content_parts)
            
            return {
                "response": response.text,
                "session_id": session_id,
                "is_new_session": is_new,
                "has_images": bool(images),
                "image_count": len(images) if images else 0
            }
            
        except Exception as e:
            print(f"Error in multimodal message: {e}")
            return {
                "response": f"Error processing your request: {str(e)}",
                "session_id": session_id,
                "error": str(e)
            }
    
    async def analyze_symptoms(self, patient_data: Dict[str, Any]) -> str:
        """Analyze patient symptoms using structured data"""
        try:
            formatted_data = self._format_patient_data(patient_data)
            prompt = SYMPTOM_ANALYSIS_PROMPT.format(patient_data=formatted_data)
            
            response = self.model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            print(f"Error analyzing symptoms: {e}")
            return "Unable to analyze symptoms at this time. Please consult a healthcare provider."
    
    def _format_patient_data(self, data: Dict[str, Any]) -> str:
        """Format patient data for analysis"""
        formatted = []
        
        if "symptoms" in data:
            formatted.append(f"Primary Symptoms: {', '.join(data['symptoms'])}")
        if "duration" in data:
            formatted.append(f"Duration: {data['duration']}")
        if "severity" in data:
            formatted.append(f"Severity: {data['severity']}/10")
        if "secondary_symptoms" in data:
            formatted.append(f"Secondary Symptoms: {', '.join(data['secondary_symptoms'])}")
        if "allergies" in data:
            formatted.append(f"Known Allergies: {', '.join(data['allergies'])}")
        if "medications" in data:
            formatted.append(f"Current Medications: {', '.join(data['medications'])}")
        if "medical_history" in data:
            formatted.append(f"Medical History: {data['medical_history']}")
        if "age" in data:
            formatted.append(f"Age: {data['age']}")
        if "gender" in data:
            formatted.append(f"Gender: {data['gender']}")
        
        return "\n".join(formatted)
    
    def detect_emergency(self, message: str) -> bool:
        """Detect if message contains emergency symptoms"""
        emergency_keywords = [
            "chest pain", "can't breathe", "difficulty breathing", "shortness of breath",
            "severe bleeding", "unconscious", "passed out", "stroke",
            "heart attack", "suicide", "suicidal", "kill myself", "overdose",
            "severe headache", "worst headache", "can't move", "paralyzed",
            "severe allergic reaction", "anaphylaxis", "throat closing",
            "severe burn", "choking", "seizure", "convulsion"
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in emergency_keywords)
    
    def clear_session(self, session_id: str) -> bool:
        """Clear a chat session"""
        if session_id in self.chat_sessions:
            del self.chat_sessions[session_id]
            return True
        return False
    
    def get_session_history(self, session_id: str) -> List[Dict[str, str]]:
        """Get full conversation history for a session"""
        if session_id not in self.chat_sessions:
            return []
        
        chat = self.chat_sessions[session_id]
        history = []
        
        for message in chat.history:
            history.append({
                "role": message.role,
                "content": message.parts[0].text
            })
        
        return history

# Create singleton instance
gemini_service = GeminiService()

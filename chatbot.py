"""
Main Chatbot orchestration module
Coordinates between preprocessing, model inference, and database operations
"""

import uuid
from typing import Tuple, List, Dict, Optional
import logging
from datetime import datetime
from model import model, intent_classifier
from database import db
from preprocessing import preprocessor, clean_text
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChatBot:
    """Main chatbot orchestrator"""
    
    def __init__(self):
        """Initialize chatbot"""
        self.model = model
        self.intent_classifier = intent_classifier
        self.db = db
        self.preprocessor = preprocessor
        self.active_sessions: Dict[str, int] = {}  # session_id -> conversation_id
        self.conversation_history: Dict[str, List[str]] = {}  # session_id -> message history
        logger.info("ChatBot initialized")
    
    def start_conversation(self, user_id: str = "anonymous") -> str:
        """
        Start a new conversation session
        
        Args:
            user_id: Identifier for the user
            
        Returns:
            Session ID for the conversation
        """
        session_id = str(uuid.uuid4())
        conv_id = self.db.create_conversation(user_id, session_id)
        self.active_sessions[session_id] = conv_id
        self.conversation_history[session_id] = []
        logger.info(f"Started new conversation: {session_id}")
        return session_id
    
    def process_message(self, user_input: str, session_id: str) -> Dict:
        """
        Process user message and generate response
        Main entry point for chatbot interaction
        
        Args:
            user_input: User's text input
            session_id: Session ID for conversation tracking
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Validate input
            if not user_input or not isinstance(user_input, str):
                return self._error_response("Invalid input format")
            
            user_input = user_input.strip()
            if len(user_input) == 0:
                return self._error_response("Input cannot be empty")
            
            if len(user_input) > 1000:
                return self._error_response("Input exceeds maximum length of 1000 characters")
            
            # Check if session exists
            if session_id not in self.active_sessions:
                logger.warning(f"Unknown session: {session_id}")
                session_id = self.start_conversation()
            
            conv_id = self.active_sessions[session_id]
            
            # Preprocess input
            cleaned_input, original_input = self.preprocessor.preprocess_input(user_input)
            
            # Classify intent
            intent, confidence = self.intent_classifier.classify_intent(cleaned_input)
            
            # Get conversation history for context
            history = self.conversation_history.get(session_id, [])
            
            # Generate response using model
            response, processing_time, response_intent = self.model.generate_response(
                user_input=cleaned_input,
                conversation_history=history
            )
            
            # Save to database
            msg_id = self.db.save_message(
                conversation_id=conv_id,
                user_input=original_input,
                bot_response=response,
                intent=intent,
                confidence=confidence,
                processing_time=processing_time
            )
            
            # Update conversation history
            history.append(cleaned_input)
            history.append(response)
            if len(history) > 10:  # Keep only recent history
                history = history[-10:]
            self.conversation_history[session_id] = history
            
            # Build response
            result = {
                'success': True,
                'message_id': msg_id,
                'session_id': session_id,
                'user_input': original_input,
                'bot_response': response,
                'intent': intent,
                'confidence': round(confidence, 3),
                'processing_time': round(processing_time, 3),
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"Message processed successfully: {intent} (confidence: {confidence:.3f})")
            return result
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return self._error_response(str(e))
    
    def get_conversation_summary(self, session_id: str) -> Dict:
        """
        Get summary of conversation
        
        Args:
            session_id: Session ID
            
        Returns:
            Dictionary with conversation summary
        """
        try:
            if session_id not in self.active_sessions:
                return {'error': 'Session not found'}
            
            conv_id = self.active_sessions[session_id]
            history = self.db.get_conversation_history(conv_id)
            stats = self.db.get_statistics(session_id)
            
            return {
                'session_id': session_id,
                'conversation_history': history,
                'statistics': stats
            }
        except Exception as e:
            logger.error(f"Error getting conversation summary: {e}")
            return {'error': str(e)}
    
    def end_conversation(self, session_id: str) -> Dict:
        """
        End a conversation session
        
        Args:
            session_id: Session ID
            
        Returns:
            Confirmation response
        """
        try:
            if session_id in self.active_sessions:
                conv_id = self.active_sessions[session_id]
                self.db.end_conversation(conv_id)
                
                # Clean up memory
                if session_id in self.conversation_history:
                    del self.conversation_history[session_id]
                del self.active_sessions[session_id]
                
                logger.info(f"Ended conversation: {session_id}")
                return {
                    'success': True,
                    'message': 'Conversation ended',
                    'session_id': session_id
                }
            else:
                return {'success': False, 'error': 'Session not found'}
        except Exception as e:
            logger.error(f"Error ending conversation: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_health_status(self) -> Dict:
        """
        Get chatbot health status
        
        Returns:
            Dictionary with health information
        """
        return {
            'status': 'healthy',
            'model': self.model.model_name,
            'device': self.model.device,
            'active_sessions': len(self.active_sessions),
            'timestamp': datetime.now().isoformat()
        }
    
    def _error_response(self, error_message: str) -> Dict:
        """
        Generate standardized error response
        
        Args:
            error_message: Error message to include
            
        Returns:
            Error response dictionary
        """
        return {
            'success': False,
            'error': error_message,
            'timestamp': datetime.now().isoformat()
        }


# Global chatbot instance
chatbot = ChatBot()


# Utility functions for direct access
def start_chat(user_id: str = "anonymous") -> str:
    """Start a new chat session"""
    return chatbot.start_conversation(user_id)


def send_message(user_input: str, session_id: str) -> Dict:
    """Send message to chatbot"""
    return chatbot.process_message(user_input, session_id)


def get_summary(session_id: str) -> Dict:
    """Get conversation summary"""
    return chatbot.get_conversation_summary(session_id)


def end_chat(session_id: str) -> Dict:
    """End a chat session"""
    return chatbot.end_conversation(session_id)


def health_check() -> Dict:
    """Check chatbot health"""
    return chatbot.get_health_status()

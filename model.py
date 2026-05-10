"""
NLP Model module for conversational AI
Uses Google Gemini 2.5 Flash API for intelligent responses
"""

import google.generativeai as genai
from typing import Tuple, Optional, List, Dict
import logging
import time
from config import (
    MODEL_NAME, MAX_RESPONSE_LENGTH, MIN_RESPONSE_LENGTH,
    TEMPERATURE, FAQ_KEYWORDS, FAQ_RESPONSES, GEMINI_API_KEY
)
from preprocessing import TextPreprocessor, clean_text

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Gemini API
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    logger.info("Gemini API configured successfully")
else:
    logger.error("GEMINI_API_KEY not found in environment variables")


class ConversationalModel:
    """Handles conversational AI using Google Gemini 2.5 Flash"""
    
    def __init__(self, model_name: str = MODEL_NAME):
        """
        Initialize the conversational model
        
        Args:
            model_name: Google Gemini model identifier
        """
        logger.info(f"Loading model: {model_name}")
        self.model_name = model_name
        
        try:
            self.model = genai.GenerativeModel(model_name)
            self.chat_sessions: Dict[str, object] = {}  # Store chat sessions per conversation
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
        
        self.preprocessor = TextPreprocessor()
    
    def generate_response(self, user_input: str, 
                         conversation_history: Optional[List[str]] = None,
                         session_id: Optional[str] = None,
                         max_length: int = MAX_RESPONSE_LENGTH,
                         temperature: float = TEMPERATURE) -> Tuple[str, float]:
        """
        Generate a contextual response using Gemini API
        
        Args:
            user_input: User's text input
            conversation_history: Previous messages for context
            session_id: Session ID for maintaining conversation context
            max_length: Maximum response length
            temperature: Sampling temperature for diversity
            
        Returns:
            Tuple of (response_text, processing_time)
        """
        start_time = time.time()
        
        try:
            # Preprocess input
            cleaned_input, original_input = self.preprocessor.preprocess_input(user_input)
            
            # Check for FAQ match first
            faq_response, intent = self._match_faq(cleaned_input)
            if faq_response:
                processing_time = time.time() - start_time
                return faq_response, processing_time, intent
            
            # Build input with context history
            input_text = self._build_context(cleaned_input, conversation_history)
            
            # Generate response using Gemini
            try:
                generation_config = {
                    "temperature": temperature,
                    "top_p": 0.95,
                    "top_k": 64,
                    "max_output_tokens": max_length,
                }
                
                response = self.model.generate_content(
                    input_text,
                    generation_config=generation_config
                )
                
                response_text = response.text
                
                processing_time = time.time() - start_time
                
                logger.info(f"Generated response in {processing_time:.3f}s")
                return response_text.strip(), processing_time, "general_conversation"
                
            except Exception as api_error:
                logger.error(f"Gemini API error: {api_error}")
                processing_time = time.time() - start_time
                return "I apologize, but I encountered an error processing your request. Please try again.", processing_time, "error"
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            processing_time = time.time() - start_time
            return "I apologize, but I encountered an error processing your request. Please try again.", processing_time, "error"
    
    def _build_context(self, user_input: str, 
                       history: Optional[List[str]] = None) -> str:
        """
        Build input with conversation context
        
        Args:
            user_input: Current user input
            history: Previous messages
            
        Returns:
            contextualized input string
        """
        if not history or len(history) == 0:
            return user_input
        
        # Limit history to recent messages
        recent_history = history[-4:] if len(history) > 4 else history
        context = " ".join(recent_history) + " " + user_input
        
        return context[:2000]  # Maintain reasonable context window for Gemini
    
    def _match_faq(self, user_input: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Check if input matches any FAQ category
        
        Args:
            user_input: Cleaned user input
            
        Returns:
            Tuple of (faq_response, faq_category) or (None, None)
        """
        user_input_lower = user_input.lower()
        
        for category, keywords in FAQ_KEYWORDS.items():
            for keyword in keywords:
                if keyword.lower() in user_input_lower:
                    response = FAQ_RESPONSES.get(category)
                    if response:
                        logger.info(f"FAQ match found: {category}")
                        return response, category
        
        return None, None


class IntentClassifier:
    """Classifies user intent for FAQ matching and routing"""
    
    def __init__(self):
        """Initialize intent classifier"""
        self.intent_keywords = FAQ_KEYWORDS
        self.intent_responses = FAQ_RESPONSES
        self.preprocessor = TextPreprocessor()
    
    def classify_intent(self, user_input: str) -> Tuple[str, float]:
        """
        Classify user input intent
        
        Args:
            user_input: User input text
            
        Returns:
            Tuple of (intent_category, confidence)
        """
        cleaned_input, _ = self.preprocessor.preprocess_input(user_input)
        tokens = self.preprocessor.tokenize(cleaned_input)
        
        intent_scores = {}
        
        for intent, keywords in self.intent_keywords.items():
            score = 0
            for token in tokens:
                for keyword in keywords:
                    if token in keyword or keyword in token:
                        score += 1
            intent_scores[intent] = score
        
        if not intent_scores or max(intent_scores.values()) == 0:
            return "general", 0.0
        
        best_intent = max(intent_scores, key=intent_scores.get)
        max_score = intent_scores[best_intent]
        confidence = min(max_score / len(tokens), 1.0)
        
        return best_intent, confidence
    
    def get_response_for_intent(self, intent: str) -> Optional[str]:
        """
        Get predefined response for intent
        
        Args:
            intent: Intent category
            
        Returns:
            Response text or None
        """
        return self.intent_responses.get(intent)


# Global model instances
logger.info("Initializing conversational model (this may take a moment)...")
model = ConversationalModel()
intent_classifier = IntentClassifier()
logger.info("AI models initialized successfully")

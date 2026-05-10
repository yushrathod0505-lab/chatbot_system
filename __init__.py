"""
AI-Powered Chatbot System for Customer Support
A complete conversational AI system with NLP, REST API, and database logging.

Main modules:
- chatbot: Main orchestration logic
- model: NLP models (DialoGPT + Intent Classifier)
- database: SQLite operations
- preprocessing: Text preprocessing
- app: Flask REST API server
- config: Configuration settings

Usage:
    # Web UI
    python app.py
    
    # Local testing
    from chatbot import chatbot
    session = chatbot.start_conversation()
    response = chatbot.process_message("Hello!", session)
"""

__version__ = "1.0.0"
__author__ = "AI Assistant"
__description__ = "AI-Powered Chatbot System for Customer Support and FAQs"

# Import main components
try:
    from chatbot import chatbot, start_chat, send_message, get_summary, end_chat, health_check
    from model import model, intent_classifier
    from database import db
    from preprocessing import preprocessor, clean_text
    
    __all__ = [
        'chatbot',
        'model',
        'intent_classifier',
        'db',
        'preprocessor',
        'start_chat',
        'send_message',
        'get_summary',
        'end_chat',
        'health_check',
        'clean_text'
    ]
except ImportError as e:
    print(f"Warning: Could not import all modules: {e}")
    print("Make sure all dependencies are installed: pip install -r requirements.txt")

# Version info
def get_version():
    return __version__

if __name__ == "__main__":
    print(f"Chatbot System v{__version__}")

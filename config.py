"""
Configuration settings for the Chatbot System
"""

import os

# Database configuration
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'chat_history.db')
DB_TIMEOUT = 30

# Flask configuration
FLASK_HOST = '127.0.0.1'
FLASK_PORT = 5000
DEBUG_MODE = True

# Model configuration
MODEL_NAME = "gemini-2.5-flash"  # Using Google Gemini 2.5 Flash
MAX_RESPONSE_LENGTH = 500
MIN_RESPONSE_LENGTH = 10
TEMPERATURE = 0.7  # Lower = more deterministic, Higher = more creative

# Gemini API configuration
import os
from dotenv import load_dotenv
load_dotenv()
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# Preprocessing configuration
USE_STOPWORD_REMOVAL = True
USE_LOWERCASING = True
USE_PUNCTUATION_REMOVAL = False
MAX_INPUT_LENGTH = 1000

# FAQ configuration
FAQ_KEYWORDS = {
    'greeting': ['hello', 'hi', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening'],
    'help': ['help', 'support', 'assist', 'need help', 'can you help'],
    'pricing': ['price', 'pricing', 'cost', 'how much', 'expensive', 'fee'],
    'hours': ['hours', 'when', 'open', 'closed', 'availability', 'schedule'],
    'contact': ['contact', 'phone', 'email', 'reach', 'call', 'address'],
    'product': ['product', 'feature', 'service', 'what do you offer', 'capabilities'],
}

# FAQ responses
FAQ_RESPONSES = {
    'greeting': "Hello! Welcome to our AI Customer Support Chatbot. How can I assist you today?",
    'help': "I'm here to help! I can assist you with FAQs, general inquiries, or provide information about our services. What would you like to know?",
    'pricing': "We offer flexible pricing plans. For detailed pricing information, please contact our sales team or visit our website.",
    'hours': "We're available 24/7 through this chatbot. For human support, our hours are Monday-Friday 9 AM to 6 PM EST.",
    'contact': "You can reach us at: Email: support@example.com | Phone: 1-800-123-4567 | Website: www.example.com",
    'product': "We offer comprehensive customer support services including technical assistance, FAQs, and 24/7 chatbot support.",
}

# Logging configuration
LOG_FILE = os.path.join(os.path.dirname(__file__), 'chatbot.log')
LOG_LEVEL = 'INFO'

# Performance configuration
CACHE_SIZE = 100  # Number of conversations to cache
CONTEXT_MEMORY_SIZE = 5  # Number of previous messages to consider for context

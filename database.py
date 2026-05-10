"""
Database module for storing and retrieving chat history
Uses SQLite for lightweight, file-based storage
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from config import DATABASE_PATH, DB_TIMEOUT
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChatDatabase:
    """Handles all database operations for storing chat history"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        """
        Initialize database connection and create tables if needed
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.timeout = DB_TIMEOUT
        self._initialize_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """
        Create a database connection with timeout
        
        Returns:
            sqlite3.Connection object
        """
        try:
            conn = sqlite3.connect(self.db_path, timeout=self.timeout)
            conn.row_factory = sqlite3.Row  # Return rows as dictionaries
            return conn
        except sqlite3.Error as e:
            logger.error(f"Database connection error: {e}")
            raise
    
    def _initialize_database(self):
        """Create tables if they don't exist"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Create conversations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    session_id TEXT UNIQUE NOT NULL,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    status TEXT DEFAULT 'active'
                )
            ''')
            
            # Create chat messages table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL,
                    user_input TEXT NOT NULL,
                    bot_response TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    intent TEXT,
                    confidence REAL,
                    processing_time REAL,
                    FOREIGN KEY (conversation_id) REFERENCES conversations(id)
                )
            ''')
            
            # Create FAQ table for tracking FAQ hits
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS faq_interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_id INTEGER NOT NULL,
                    faq_category TEXT,
                    matched BOOLEAN DEFAULT 0,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (message_id) REFERENCES chat_messages(id)
                )
            ''')
            
            # Create indexes for better query performance
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_session_id 
                ON conversations(session_id)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_conversation_timestamp 
                ON chat_messages(conversation_id, timestamp)
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Database initialized successfully")
            
        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {e}")
            raise
    
    def create_conversation(self, user_id: str, session_id: str) -> int:
        """
        Create a new conversation session
        
        Args:
            user_id: User identifier
            session_id: Unique session identifier
            
        Returns:
            Conversation ID
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO conversations (user_id, session_id)
                VALUES (?, ?)
            ''', (user_id, session_id))
            conn.commit()
            conv_id = cursor.lastrowid
            conn.close()
            logger.info(f"Created conversation {conv_id} for user {user_id}")
            return conv_id
        except sqlite3.Error as e:
            logger.error(f"Error creating conversation: {e}")
            raise
    
    def save_message(self, conversation_id: int, user_input: str, 
                     bot_response: str, intent: Optional[str] = None,
                     confidence: Optional[float] = None, 
                     processing_time: Optional[float] = None) -> int:
        """
        Save a user-bot message exchange to the database
        
        Args:
            conversation_id: ID of the conversation
            user_input: User's input text
            bot_response: Bot's response text
            intent: Detected intent category
            confidence: Confidence score for intent
            processing_time: Time taken to generate response
            
        Returns:
            Message ID
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO chat_messages 
                (conversation_id, user_input, bot_response, intent, confidence, processing_time)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (conversation_id, user_input, bot_response, intent, confidence, processing_time))
            conn.commit()
            msg_id = cursor.lastrowid
            conn.close()
            logger.debug(f"Saved message {msg_id} to conversation {conversation_id}")
            return msg_id
        except sqlite3.Error as e:
            logger.error(f"Error saving message: {e}")
            raise
    
    def get_conversation_history(self, conversation_id: int, limit: int = 50) -> List[Dict]:
        """
        Retrieve conversation history
        
        Args:
            conversation_id: ID of the conversation
            limit: Maximum number of messages to retrieve
            
        Returns:
            List of message dictionaries
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, user_input, bot_response, timestamp, intent, confidence
                FROM chat_messages
                WHERE conversation_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (conversation_id, limit))
            rows = cursor.fetchall()
            conn.close()
            return [dict(row) for row in reversed(rows)]
        except sqlite3.Error as e:
            logger.error(f"Error retrieving conversation history: {e}")
            raise
    
    def get_recent_context(self, conversation_id: int, context_size: int = 5) -> List[Dict]:
        """
        Get recent messages for context awareness
        
        Args:
            conversation_id: ID of the conversation
            context_size: Number of recent messages to retrieve
            
        Returns:
            List of recent messages
        """
        return self.get_conversation_history(conversation_id, limit=context_size)
    
    def get_statistics(self, session_id: str) -> Dict:
        """
        Get conversation statistics
        
        Args:
            session_id: Session ID
            
        Returns:
            Dictionary with statistics
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Get conversation info
            cursor.execute('''
                SELECT id FROM conversations WHERE session_id = ?
            ''', (session_id,))
            conv_result = cursor.fetchone()
            
            if not conv_result:
                conn.close()
                return {}
            
            conv_id = conv_result['id']
            
            # Get message count
            cursor.execute('''
                SELECT COUNT(*) as count FROM chat_messages WHERE conversation_id = ?
            ''', (conv_id,))
            msg_count = cursor.fetchone()['count']
            
            # Get average response time
            cursor.execute('''
                SELECT AVG(processing_time) as avg_time FROM chat_messages 
                WHERE conversation_id = ?
            ''', (conv_id,))
            avg_time = cursor.fetchone()['avg_time'] or 0
            
            # Get intent distribution
            cursor.execute('''
                SELECT intent, COUNT(*) as count FROM chat_messages 
                WHERE conversation_id = ? AND intent IS NOT NULL
                GROUP BY intent
            ''', (conv_id,))
            intent_dist = {row['intent']: row['count'] for row in cursor.fetchall()}
            
            conn.close()
            
            return {
                'conversation_id': conv_id,
                'message_count': msg_count,
                'average_response_time': round(avg_time, 3),
                'intent_distribution': intent_dist
            }
        except sqlite3.Error as e:
            logger.error(f"Error retrieving statistics: {e}")
            raise
    
    def end_conversation(self, conversation_id: int):
        """
        Mark a conversation as ended
        
        Args:
            conversation_id: ID of the conversation
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE conversations 
                SET end_time = CURRENT_TIMESTAMP, status = 'ended'
                WHERE id = ?
            ''', (conversation_id,))
            conn.commit()
            conn.close()
            logger.info(f"Ended conversation {conversation_id}")
        except sqlite3.Error as e:
            logger.error(f"Error ending conversation: {e}")
            raise
    
    def clear_old_sessions(self, days: int = 30):
        """
        Delete conversations older than specified days (maintenance)
        
        Args:
            days: Number of days to retain
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM chat_messages 
                WHERE conversation_id IN (
                    SELECT id FROM conversations 
                    WHERE datetime(end_time or start_time) < datetime('now', '-' || ? || ' days')
                )
            ''', (days,))
            cursor.execute('''
                DELETE FROM conversations 
                WHERE datetime(end_time or start_time) < datetime('now', '-' || ? || ' days')
            ''', (days,))
            conn.commit()
            deleted_count = cursor.rowcount
            conn.close()
            logger.info(f"Cleared {deleted_count} old sessions")
        except sqlite3.Error as e:
            logger.error(f"Error clearing old sessions: {e}")
            raise


# Global database instance
db = ChatDatabase()

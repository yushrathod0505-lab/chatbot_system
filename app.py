"""
Flask REST API for the Chatbot System
Provides endpoints for chatbot interaction and management
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import logging
from datetime import datetime
import os
from pathlib import Path

# Import chatbot modules
from chatbot import chatbot, start_chat, send_message, get_summary, end_chat, health_check
from config import FLASK_HOST, FLASK_PORT, DEBUG_MODE

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, 
            template_folder='templates',
            static_folder='static',
            static_url_path='/static')

# Enable CORS for all routes
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Error handling
class APIError(Exception):
    """Custom API error"""
    def __init__(self, message, status_code=400, payload=None):
        super().__init__()
        self.message = message
        self.status_code = status_code
        self.payload = payload

    def to_dict(self):
        rv = dict(self.payload or ())
        rv['error'] = self.message
        return rv

@app.errorhandler(APIError)
def handle_api_error(error):
    """Handle custom API errors"""
    response = jsonify(error.to_dict())
    response.status_code = error.status_code
    return response

@app.errorhandler(404)
def handle_404(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def handle_500(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


# ==================== HTML ROUTES ====================

@app.route('/')
def index():
    """Serve the main chatbot interface"""
    return render_template('index.html')

@app.route('/api/static/<path:filename>')
def serve_static(filename):
    """Serve static files"""
    return send_from_directory('static', filename)


# ==================== API ROUTES ====================

@app.route('/api/health', methods=['GET'])
def api_health():
    """
    Check chatbot health status
    
    Returns:
        JSON with health information
    """
    try:
        status = health_check()
        return jsonify(status), 200
    except Exception as e:
        logger.error(f"Health check error: {e}")
        raise APIError('Health check failed', 500)


@app.route('/api/start', methods=['POST'])
def api_start_conversation():
    """
    Start a new conversation session
    
    Body: {"user_id": "optional_user_id"}
    
    Returns:
        JSON with session_id
    """
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id', 'anonymous')
        
        # Validate input
        if not isinstance(user_id, str) or len(user_id) == 0:
            raise APIError('Invalid user_id format', 400)
        
        session_id = start_chat(user_id)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'user_id': user_id,
            'timestamp': datetime.now().isoformat(),
            'message': 'Conversation started successfully'
        }), 201
        
    except APIError:
        raise
    except Exception as e:
        logger.error(f"Start conversation error: {e}")
        raise APIError('Failed to start conversation', 500)


@app.route('/api/message', methods=['POST'])
def api_send_message():
    """
    Send a message to the chatbot
    
    Body: {
        "session_id": "required_session_id",
        "message": "user_message"
    }
    
    Returns:
        JSON with bot response and metadata
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data:
            raise APIError('Request body is required', 400)
        
        session_id = data.get('session_id')
        user_message = data.get('message')
        
        if not session_id or not isinstance(session_id, str):
            raise APIError('session_id is required and must be a string', 400)
        
        if not user_message or not isinstance(user_message, str):
            raise APIError('message is required and must be a string', 400)
        
        # Process message
        result = send_message(user_message, session_id)
        
        if not result.get('success', False):
            raise APIError(result.get('error', 'Unknown error'), 400)
        
        # Return response
        return jsonify({
            'success': True,
            'session_id': session_id,
            'message_id': result.get('message_id'),
            'user_input': result.get('user_input'),
            'bot_response': result.get('bot_response'),
            'intent': result.get('intent'),
            'confidence': result.get('confidence'),
            'processing_time_ms': round(result.get('processing_time', 0) * 1000, 2),
            'timestamp': result.get('timestamp')
        }), 200
        
    except APIError:
        raise
    except Exception as e:
        logger.error(f"Message processing error: {e}")
        raise APIError('Failed to process message', 500)


@app.route('/api/chat/<session_id>', methods=['GET'])
def api_get_conversation(session_id):
    """
    Get conversation history and summary
    
    Args:
        session_id: Session ID (URL parameter)
    
    Returns:
        JSON with conversation history and statistics
    """
    try:
        # Validate session_id
        if not session_id or not isinstance(session_id, str):
            raise APIError('Invalid session_id', 400)
        
        summary = get_summary(session_id)
        
        if 'error' in summary:
            raise APIError(summary['error'], 404)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'conversation_history': summary.get('conversation_history', []),
            'statistics': summary.get('statistics', {}),
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except APIError:
        raise
    except Exception as e:
        logger.error(f"Get conversation error: {e}")
        raise APIError('Failed to retrieve conversation', 500)


@app.route('/api/end/<session_id>', methods=['POST'])
def api_end_conversation(session_id):
    """
    End a conversation session
    
    Args:
        session_id: Session ID (URL parameter)
    
    Returns:
        JSON confirmation
    """
    try:
        # Validate session_id
        if not session_id or not isinstance(session_id, str):
            raise APIError('Invalid session_id', 400)
        
        result = end_chat(session_id)
        
        if not result.get('success', False):
            raise APIError(result.get('error', 'Unknown error'), 400)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': 'Conversation ended successfully',
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except APIError:
        raise
    except Exception as e:
        logger.error(f"End conversation error: {e}")
        raise APIError('Failed to end conversation', 500)


# ==================== BATCH OPERATIONS ====================

@app.route('/api/batch', methods=['POST'])
def api_batch_messages():
    """
    Process multiple messages in a batch
    Useful for testing and bulk operations
    
    Body: {
        "session_id": "session_id",
        "messages": ["message1", "message2", ...]
    }
    
    Returns:
        JSON with array of responses
    """
    try:
        data = request.get_json()
        
        if not data:
            raise APIError('Request body is required', 400)
        
        session_id = data.get('session_id')
        messages = data.get('messages', [])
        
        if not session_id:
            raise APIError('session_id is required', 400)
        
        if not isinstance(messages, list) or len(messages) == 0:
            raise APIError('messages must be a non-empty array', 400)
        
        if len(messages) > 20:
            raise APIError('Maximum 20 messages per batch', 400)
        
        # Process each message
        responses = []
        for user_message in messages:
            result = send_message(user_message, session_id)
            responses.append(result)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'batch_size': len(responses),
            'responses': responses,
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except APIError:
        raise
    except Exception as e:
        logger.error(f"Batch processing error: {e}")
        raise APIError('Failed to process batch', 500)


# ==================== INFO ROUTES ====================

@app.route('/api/info', methods=['GET'])
def api_info():
    """
    Get API information and available endpoints
    
    Returns:
        JSON with API documentation
    """
    return jsonify({
        'api_name': 'AI Chatbot System API',
        'version': '1.0.0',
        'description': 'REST API for conversational AI chatbot with context awareness',
        'endpoints': {
            'GET /api/health': 'Check chatbot health status',
            'POST /api/start': 'Start new conversation (body: {user_id})',
            'POST /api/message': 'Send message (body: {session_id, message})',
            'GET /api/chat/<session_id>': 'Get conversation history',
            'POST /api/end/<session_id>': 'End conversation',
            'POST /api/batch': 'Process multiple messages (body: {session_id, messages})',
            'GET /api/info': 'Get API information'
        },
        'timestamp': datetime.now().isoformat()
    }), 200


def run_server(host: str = FLASK_HOST, port: int = FLASK_PORT, debug: bool = DEBUG_MODE):
    """
    Run the Flask development server
    
    Args:
        host: Server host
        port: Server port
        debug: Debug mode flag
    """
    logger.info(f"Starting Flask server on {host}:{port}")
    app.run(host=host, port=port, debug=debug, use_reloader=False)


if __name__ == '__main__':
    # Create necessary directories
    Path('templates').mkdir(exist_ok=True)
    Path('static').mkdir(exist_ok=True)
    
    # Run server
    run_server()

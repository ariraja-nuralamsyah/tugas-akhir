"""
Chatbot Routes
API endpoints for chatbot functionality
"""

from flask import Blueprint, request, jsonify
from services.chatbot_service import ChatbotService
from utils.jwt_utils import token_required, get_current_user_id

# Create blueprint
chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/api/chatbot')

# Initialize chatbot service
chatbot_service = ChatbotService()

@chatbot_bp.route('/message', methods=['POST'])
@token_required
def send_message():
    """
    Send message to chatbot and get AI response
    
    Request Body:
        {
            "message": "Bagaimana cara mengelola keuangan UMKM?"
        }
    
    Response:
        Success (200):
        {
            "status": "success",
            "response": {
                "message": "AI response here...",
                "context": {
                    "financial_data_used": true,
                    "knowledge_articles_found": 3,
                    "timestamp": "2025-01-03T10:00:00"
                }
            }
        }
    """
    try:
        # Get user ID from JWT token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User ID tidak ditemukan dalam token'
            }), 401
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({
                'status': 'error',
                'message': 'Pesan tidak boleh kosong'
            }), 400
        
        # Process message
        success, result = chatbot_service.process_message(user_id, message)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 400
        
        return jsonify({
            'status': 'success',
            'response': result
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@chatbot_bp.route('/history', methods=['GET'])
@token_required
def get_history():
    """
    Get chat history for current user
    
    Query Parameters:
        - limit: Maximum number of messages (default: 50)
    
    Response:
        Success (200):
        {
            "status": "success",
            "count": 10,
            "messages": [
                {
                    "id": "...",
                    "role": "user",
                    "message": "...",
                    "timestamp": "2025-01-03T10:00:00"
                },
                {
                    "id": "...",
                    "role": "assistant",
                    "message": "...",
                    "timestamp": "2025-01-03T10:00:05"
                }
            ]
        }
    """
    try:
        # Get user ID from JWT token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User ID tidak ditemukan dalam token'
            }), 401
        
        # Get limit parameter
        limit = request.args.get('limit', 50, type=int)
        
        # Validate limit
        if limit < 1 or limit > 100:
            limit = 50
        
        # Get chat history
        messages = chatbot_service.get_chat_history(user_id, limit)
        
        return jsonify({
            'status': 'success',
            'count': len(messages),
            'messages': messages
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@chatbot_bp.route('/history', methods=['DELETE'])
@token_required
def clear_history():
    """
    Clear chat history for current user
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Berhasil menghapus 10 pesan"
        }
    """
    try:
        # Get user ID from JWT token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User ID tidak ditemukan dalam token'
            }), 401
        
        # Clear history
        success, message = chatbot_service.clear_chat_history(user_id)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        return jsonify({
            'status': 'success',
            'message': message
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@chatbot_bp.route('/suggestions', methods=['GET'])
@token_required
def get_suggestions():
    """
    Get suggested questions based on user's financial data
    
    Response:
        Success (200):
        {
            "status": "success",
            "suggestions": [
                "Bagaimana cara mengelola keuangan UMKM yang baik?",
                "Berapa pengeluaran saya bulan ini?",
                "Kategori mana yang paling boros?",
                ...
            ]
        }
    """
    try:
        # Get user ID from JWT token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User ID tidak ditemukan dalam token'
            }), 401
        
        # Get suggestions
        suggestions = chatbot_service.get_suggested_questions(user_id)
        
        return jsonify({
            'status': 'success',
            'suggestions': suggestions
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@chatbot_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for chatbot service
    
    Response:
        Success (200):
        {
            "status": "ok",
            "message": "Chatbot service is running",
            "features": {
                "ai_enabled": true,
                "knowledge_base_enabled": true,
                "financial_context_enabled": true
            }
        }
    """
    try:
        return jsonify({
            'status': 'ok',
            'message': 'Chatbot service is running',
            'features': {
                'ai_enabled': True,
                'knowledge_base_enabled': True,
                'financial_context_enabled': True,
                'chat_history_enabled': True
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

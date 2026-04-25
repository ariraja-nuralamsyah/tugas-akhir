"""
Chatbot Tests
Tests for AI chatbot functionality with Gemini and Solr integration
"""
import pytest


class TestChatbotQuery:
    """Test chatbot query processing"""
    
    def test_send_chat_message(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test sending a chat message with mocked external dependencies"""
        message_data = {
            'message': 'Bagaimana cara mengelola keuangan bisnis?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'response' in data
        assert isinstance(data['response'], dict)
    
    def test_send_empty_message(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test sending empty message"""
        message_data = {
            'message': ''
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'
    
    def test_send_message_without_data(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test sending request without message data"""
        response = client.post('/api/chatbot/message',
                             json={},
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'


class TestChatHistory:
    """Test chat history functionality"""
    
    def test_get_chat_history(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test getting chat history with mocked external dependencies"""
        # Send some messages first
        client.post('/api/chatbot/message',
                   json={'message': 'Test message 1'},
                   headers=auth_headers)
        client.post('/api/chatbot/message',
                   json={'message': 'Test message 2'},
                   headers=auth_headers)
        
        response = client.get('/api/chatbot/history', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'messages' in data
        assert isinstance(data['messages'], list)
    
    def test_get_chat_history_with_limit(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test getting chat history with limit"""
        # Send multiple messages
        for i in range(5):
            client.post('/api/chatbot/message',
                       json={'message': f'Test message {i}'},
                       headers=auth_headers)
        
        response = client.get('/api/chatbot/history?limit=3', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert len(data['messages']) <= 3
    
    def test_clear_chat_history(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test clearing chat history with mocked external dependencies"""
        # Send some messages
        client.post('/api/chatbot/message',
                   json={'message': 'Test message'},
                   headers=auth_headers)
        
        # Clear history
        response = client.delete('/api/chatbot/history', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        
        # Verify history is empty
        history_response = client.get('/api/chatbot/history', headers=auth_headers)
        history_data = history_response.get_json()
        assert len(history_data['messages']) == 0


class TestChatbotAuthentication:
    """Test chatbot endpoint authentication"""
    
    def test_chat_without_auth(self, client, clean_db):
        """Test sending chat message without authentication"""
        message_data = {
            'message': 'Test message'
        }
        
        response = client.post('/api/chatbot/message', json=message_data)
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'
    
    def test_get_history_without_auth(self, client, clean_db):
        """Test getting chat history without authentication"""
        response = client.get('/api/chatbot/history')
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'
    
    def test_clear_history_without_auth(self, client, clean_db):
        """Test clearing chat history without authentication"""
        response = client.delete('/api/chatbot/history')
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'


class TestChatbotIntegration:
    """Test chatbot integration"""
    
    def test_chatbot_response_format(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test chatbot response format with mocked external dependencies"""
        message_data = {
            'message': 'Test question'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert 'status' in data
        assert 'response' in data
        assert isinstance(data['response'], dict)
    
    def test_get_suggestions(self, client, clean_db, auth_headers):
        """Test getting suggested questions (no external dependencies needed)"""
        response = client.get('/api/chatbot/suggestions', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'suggestions' in data
        assert isinstance(data['suggestions'], list)

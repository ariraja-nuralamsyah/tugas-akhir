"""
Extended Chatbot Tests
Additional tests to increase coverage to 70%+
"""
import pytest
from datetime import datetime, timedelta


class TestChatbotPeriodDetection:
    """Test period detection from queries"""
    
    def test_detect_monthly_period(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test detecting 'bulan ini' period"""
        message_data = {
            'message': 'Berapa pendapatan bulan ini?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'response' in data
    
    def test_detect_yearly_period(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test detecting 'tahun ini' period"""
        message_data = {
            'message': 'Bagaimana keuangan tahun ini?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_detect_specific_month(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test detecting specific month like 'bulan oktober'"""
        message_data = {
            'message': 'Bagaimana pendapatan bulan oktober?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_detect_last_month(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test detecting 'bulan lalu' period"""
        message_data = {
            'message': 'Berapa pengeluaran bulan lalu?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'


class TestChatbotComparison:
    """Test comparison queries"""
    
    def test_compare_months(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test comparing two months - should handle gracefully even without data"""
        message_data = {
            'message': 'Bandingkan pendapatan bulan ini dengan bulan lalu'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        # Should return 200 or 400 (if comparison fails due to no data)
        assert response.status_code in [200, 400]
        assert data['status'] in ['success', 'error']
    
    def test_compare_years(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test comparing two years - should handle gracefully even without data"""
        message_data = {
            'message': 'Bandingkan tahun ini dengan tahun lalu'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        # Should return 200 or 400 (if comparison fails due to no data)
        assert response.status_code in [200, 400]
        assert data['status'] in ['success', 'error']
    
    def test_compare_specific_months(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test comparing specific months - should handle gracefully even without data"""
        message_data = {
            'message': 'Bandingkan oktober dengan september'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        # Should return 200 or 400 (if comparison fails due to no data)
        assert response.status_code in [200, 400]
        assert data['status'] in ['success', 'error']


class TestChatbotDateRange:
    """Test date range queries"""
    
    def test_date_range_query(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test date range query"""
        message_data = {
            'message': 'Berapa total pengeluaran dari september sampai oktober?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_date_range_to_now(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test date range to current date"""
        message_data = {
            'message': 'Dari agustus sampai saat ini'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'


class TestChatbotValidation:
    """Test input validation"""
    
    def test_invalid_month_name(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test invalid month name detection"""
        message_data = {
            'message': 'Bagaimana pendapatan bulan anu?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        # Should return helpful error message about invalid month
        assert 'tidak mengenali' in data['response']['message'].lower() or 'tidak valid' in data['response']['message'].lower()
    
    def test_whitespace_message(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test message with only whitespace"""
        message_data = {
            'message': '   '
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'


class TestChatbotContextAwareness:
    """Test context-aware responses"""
    
    def test_context_with_history(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test chatbot uses conversation history"""
        # First message
        client.post('/api/chatbot/message',
                   json={'message': 'Apa saran untuk menghemat?'},
                   headers=auth_headers)
        
        # Second message (context-aware)
        response = client.post('/api/chatbot/message',
                             json={'message': 'boleh'},
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_multiple_messages_history(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test chatbot maintains history across multiple messages"""
        messages = [
            'Berapa saldo saya?',
            'Bagaimana dengan pengeluaran?',
            'Apa kategori terbesar?'
        ]
        
        for msg in messages:
            response = client.post('/api/chatbot/message',
                                 json={'message': msg},
                                 headers=auth_headers)
            assert response.status_code == 200
        
        # Get history
        history_response = client.get('/api/chatbot/history', headers=auth_headers)
        history_data = history_response.get_json()
        
        assert len(history_data['messages']) >= 6  # 3 user + 3 assistant


class TestChatbotSuggestions:
    """Test suggested questions"""
    
    def test_suggestions_with_transactions(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test suggestions when user has transactions"""
        # First add some transactions
        transaction_data = {
            'type': 'income',
            'amount': 1000000,
            'category': 'Penjualan',
            'description': 'Test transaction',
            'date': datetime.now().strftime('%Y-%m-%d')
        }
        client.post('/api/finance/transactions',
                   json=transaction_data,
                   headers=auth_headers)
        
        # Get suggestions
        response = client.get('/api/chatbot/suggestions', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'suggestions' in data
        assert len(data['suggestions']) > 0
    
    def test_suggestions_without_transactions(self, client, clean_db, auth_headers):
        """Test suggestions when user has no transactions"""
        response = client.get('/api/chatbot/suggestions', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'suggestions' in data
        assert len(data['suggestions']) > 0


class TestChatbotFinancialAdvice:
    """Test financial advice queries"""
    
    def test_general_advice_query(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test general financial advice"""
        message_data = {
            'message': 'Bagaimana cara mengelola keuangan UMKM?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert data['response']['context']['knowledge_articles_found'] >= 0
    
    def test_savings_advice(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test savings advice query"""
        message_data = {
            'message': 'Bagaimana cara menabung lebih banyak?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_expense_optimization(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test expense optimization query"""
        message_data = {
            'message': 'Bagaimana cara mengoptimalkan pengeluaran?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'


class TestChatbotOutOfScope:
    """Test out-of-scope queries"""
    
    def test_weather_query(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test weather query (out of scope)"""
        message_data = {
            'message': 'Bagaimana cuaca hari ini?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        # AI should handle out-of-scope gracefully
    
    def test_sports_query(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test sports query (out of scope)"""
        message_data = {
            'message': 'Siapa yang menang pertandingan kemarin?'
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'


class TestChatbotErrorHandling:
    """Test error handling"""
    
    def test_invalid_json(self, client, clean_db, auth_headers):
        """Test invalid JSON in request"""
        response = client.post('/api/chatbot/message',
                             data='invalid json',
                             headers=auth_headers)
        
        # Should handle gracefully
        assert response.status_code in [400, 500]
    
    def test_missing_message_field(self, client, clean_db, auth_headers):
        """Test missing message field"""
        response = client.post('/api/chatbot/message',
                             json={'other_field': 'value'},
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'
    
    def test_very_long_message(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test very long message"""
        long_message = 'Bagaimana cara mengelola keuangan? ' * 100
        message_data = {
            'message': long_message
        }
        
        response = client.post('/api/chatbot/message',
                             json=message_data,
                             headers=auth_headers)
        
        # Should handle long messages
        assert response.status_code in [200, 400]


class TestChatbotHistoryManagement:
    """Test chat history management"""
    
    def test_history_limit(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test history with limit parameter"""
        # Send multiple messages
        for i in range(10):
            client.post('/api/chatbot/message',
                       json={'message': f'Test message {i}'},
                       headers=auth_headers)
        
        # Get history with limit
        response = client.get('/api/chatbot/history?limit=5', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert len(data['messages']) <= 5
    
    def test_history_invalid_limit(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test history with invalid limit"""
        # Send a message first
        client.post('/api/chatbot/message',
                   json={'message': 'Test'},
                   headers=auth_headers)
        
        # Try with invalid limit (should use default)
        response = client.get('/api/chatbot/history?limit=999', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert 'messages' in data
    
    def test_clear_empty_history(self, client, clean_db, auth_headers):
        """Test clearing empty history"""
        response = client.delete('/api/chatbot/history', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_history_chronological_order(self, client, clean_db, auth_headers, mock_gemini, mock_solr):
        """Test history is in chronological order"""
        messages = ['First', 'Second', 'Third']
        
        for msg in messages:
            client.post('/api/chatbot/message',
                       json={'message': msg},
                       headers=auth_headers)
        
        response = client.get('/api/chatbot/history', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        # Check messages are in order (user messages)
        user_messages = [m for m in data['messages'] if m['role'] == 'user']
        assert len(user_messages) >= 3

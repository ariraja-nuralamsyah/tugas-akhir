"""
Error Handling Tests
Tests for error handling and edge cases
"""
import pytest


class TestErrorHandling:
    """Test error handling"""
    
    def test_404_not_found(self, client):
        """Test 404 error handling"""
        response = client.get('/api/nonexistent')
        data = response.get_json()
        
        assert response.status_code == 404
        assert data['status'] == 'error'
    
    def test_invalid_json(self, client, auth_headers):
        """Test invalid JSON handling"""
        response = client.post('/api/finance/transactions',
                             data='invalid json',
                             headers=auth_headers,
                             content_type='application/json')
        
        assert response.status_code in [400, 500]
    
    def test_missing_auth_header(self, client):
        """Test missing authorization header"""
        response = client.get('/api/finance/transactions')
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'
    
    def test_malformed_auth_header(self, client):
        """Test malformed authorization header"""
        headers = {
            'Authorization': 'InvalidFormat token123',
            'Content-Type': 'application/json'
        }
        
        response = client.get('/api/finance/transactions', headers=headers)
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'


class TestConcurrentOperations:
    """Test concurrent operations"""
    
    def test_multiple_transactions_same_time(self, client, clean_db, auth_headers):
        """Test creating multiple transactions"""
        transactions = []
        for i in range(5):
            transaction_data = {
                'type': 'income',
                'amount': 1000000 + (i * 100000),
                'category': 'Penjualan',
                'date': '2025-01-15T10:00:00'
            }
            
            response = client.post('/api/finance/transactions',
                                 json=transaction_data,
                                 headers=auth_headers)
            assert response.status_code == 201
            transactions.append(response.get_json()['transaction']['id'])
        
        # Verify all transactions exist
        response = client.get('/api/finance/transactions', headers=auth_headers)
        data = response.get_json()
        assert data['count'] >= 5


class TestDataIntegrity:
    """Test data integrity"""
    
    def test_transaction_user_isolation(self, client, clean_db):
        """Test that users can only see their own transactions"""
        # Create first user and transaction
        user1_data = {
            'name': 'User 1',
            'email': 'user1@example.com',
            'password': 'SecurePass123!',
            'business_name': 'Business 1',
            'business_type': 'Retail'
        }
        client.post('/api/auth/register', json=user1_data)
        
        login1 = client.post('/api/auth/login', json={
            'email': user1_data['email'],
            'password': user1_data['password']
        })
        token1 = login1.get_json()['token']
        headers1 = {'Authorization': f'Bearer {token1}', 'Content-Type': 'application/json'}
        
        # Create transaction for user 1
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 1000000, 'category': 'Penjualan', 
                         'date': '2025-01-15T10:00:00'},
                   headers=headers1)
        
        # Create second user
        user2_data = {
            'name': 'User 2',
            'email': 'user2@example.com',
            'password': 'SecurePass123!',
            'business_name': 'Business 2',
            'business_type': 'Retail'
        }
        client.post('/api/auth/register', json=user2_data)
        
        login2 = client.post('/api/auth/login', json={
            'email': user2_data['email'],
            'password': user2_data['password']
        })
        token2 = login2.get_json()['token']
        headers2 = {'Authorization': f'Bearer {token2}', 'Content-Type': 'application/json'}
        
        # User 2 should not see user 1's transactions
        response = client.get('/api/finance/transactions', headers=headers2)
        data = response.get_json()
        assert data['count'] == 0


class TestHealthChecks:
    """Test health check endpoints"""
    
    def test_api_health(self, client):
        """Test API health check"""
        response = client.get('/api/health')
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'ok'
    
    def test_chatbot_health(self, client):
        """Test chatbot health check"""
        response = client.get('/api/chatbot/health')
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'ok'


class TestLargeDatasets:
    """Test with large datasets"""
    
    def test_many_transactions(self, client, clean_db, auth_headers):
        """Test handling many transactions"""
        # Create 20 transactions
        for i in range(20):
            transaction_data = {
                'type': 'income' if i % 2 == 0 else 'expense',
                'amount': 100000 * (i + 1),
                'category': 'Penjualan' if i % 2 == 0 else 'Bahan Baku',
                'date': f'2025-01-{(i % 28) + 1:02d}T10:00:00'
            }
            
            response = client.post('/api/finance/transactions',
                                 json=transaction_data,
                                 headers=auth_headers)
            assert response.status_code == 201
        
        # Get all transactions
        response = client.get('/api/finance/transactions', headers=auth_headers)
        data = response.get_json()
        assert data['count'] >= 20
    
    def test_summary_with_many_transactions(self, client, clean_db, auth_headers):
        """Test summary calculation with many transactions"""
        # Create transactions
        for i in range(10):
            client.post('/api/finance/transactions',
                       json={'type': 'income', 'amount': 1000000, 'category': 'Penjualan', 
                             'date': '2025-01-15T10:00:00'},
                       headers=auth_headers)
        
        response = client.get('/api/finance/summary', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['summary']['total_income'] >= 10000000

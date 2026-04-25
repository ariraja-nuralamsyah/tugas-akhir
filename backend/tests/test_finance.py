"""
Finance/Transaction Tests
Tests for transaction CRUD operations and financial summaries
"""
import pytest
from datetime import datetime, timedelta


class TestTransactionCreate:
    """Test transaction creation"""
    
    def test_create_income_transaction(self, client, clean_db, auth_headers):
        """Test creating an income transaction"""
        transaction_data = {
            'type': 'income',
            'amount': 1000000,
            'category': 'Penjualan',
            'date': '2025-01-15T10:00:00',
            'description': 'Test income transaction'
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 201
        assert data['status'] == 'success'
        assert 'transaction' in data
        assert data['transaction']['type'] == 'income'
        assert data['transaction']['amount'] == 1000000
    
    def test_create_expense_transaction(self, client, clean_db, auth_headers):
        """Test creating an expense transaction"""
        transaction_data = {
            'type': 'expense',
            'amount': 500000,
            'category': 'Bahan Baku',
            'date': '2025-01-15T10:00:00',
            'description': 'Test expense transaction'
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 201
        assert data['status'] == 'success'
        assert data['transaction']['type'] == 'expense'
        assert data['transaction']['amount'] == 500000
    
    def test_create_transaction_missing_fields(self, client, clean_db, auth_headers):
        """Test creating transaction with missing required fields"""
        transaction_data = {
            'type': 'income',
            'amount': 1000000
            # Missing category and date
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'
    
    def test_create_transaction_invalid_type(self, client, clean_db, auth_headers):
        """Test creating transaction with invalid type"""
        transaction_data = {
            'type': 'invalid_type',
            'amount': 1000000,
            'category': 'Penjualan',
            'date': '2025-01-15T10:00:00'
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'
    
    def test_create_transaction_negative_amount(self, client, clean_db, auth_headers):
        """Test creating transaction with negative amount"""
        transaction_data = {
            'type': 'income',
            'amount': -1000000,
            'category': 'Penjualan',
            'date': '2025-01-15T10:00:00'
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'


class TestTransactionRead:
    """Test transaction retrieval"""
    
    def test_get_all_transactions(self, client, clean_db, auth_headers):
        """Test getting all transactions"""
        # Create some transactions first
        for i in range(3):
            client.post('/api/finance/transactions',
                       json={
                           'type': 'income',
                           'amount': 1000000 + (i * 100000),
                           'category': 'Penjualan',
                           'date': '2025-01-15T10:00:00'
                       },
                       headers=auth_headers)
        
        response = client.get('/api/finance/transactions', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert data['count'] >= 3
        assert 'transactions' in data
    
    def test_get_transactions_by_type(self, client, clean_db, auth_headers):
        """Test filtering transactions by type"""
        # Create income and expense transactions
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 1000000, 'category': 'Penjualan', 'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        client.post('/api/finance/transactions',
                   json={'type': 'expense', 'amount': 500000, 'category': 'Bahan Baku', 'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        
        response = client.get('/api/finance/transactions?type=income', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert all(t['type'] == 'income' for t in data['transactions'])
    
    def test_get_transaction_by_id(self, client, clean_db, auth_headers):
        """Test getting a single transaction by ID"""
        # Create a transaction
        create_response = client.post('/api/finance/transactions',
                                     json={
                                         'type': 'income',
                                         'amount': 1000000,
                                         'category': 'Penjualan',
                                         'date': '2025-01-15T10:00:00'
                                     },
                                     headers=auth_headers)
        transaction_id = create_response.get_json()['transaction']['id']
        
        # Get the transaction
        response = client.get(f'/api/finance/transactions/{transaction_id}', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert data['transaction']['id'] == transaction_id
    
    def test_get_nonexistent_transaction(self, client, clean_db, auth_headers):
        """Test getting a transaction that doesn't exist"""
        response = client.get('/api/finance/transactions/nonexistent_id', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 404
        assert data['status'] == 'error'


class TestTransactionUpdate:
    """Test transaction updates"""
    
    def test_update_transaction(self, client, clean_db, auth_headers):
        """Test updating a transaction"""
        # Create a transaction
        create_response = client.post('/api/finance/transactions',
                                     json={
                                         'type': 'income',
                                         'amount': 1000000,
                                         'category': 'Penjualan',
                                         'date': '2025-01-15T10:00:00'
                                     },
                                     headers=auth_headers)
        transaction_id = create_response.get_json()['transaction']['id']
        
        # Update the transaction
        update_data = {
            'type': 'income',
            'amount': 1500000,
            'category': 'Investasi',
            'date': '2025-01-16T10:00:00',
            'description': 'Updated transaction'
        }
        
        response = client.put(f'/api/finance/transactions/{transaction_id}',
                            json=update_data,
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert data['transaction']['amount'] == 1500000
        assert data['transaction']['category'] == 'Investasi'
    
    def test_update_nonexistent_transaction(self, client, clean_db, auth_headers):
        """Test updating a transaction that doesn't exist"""
        update_data = {
            'type': 'income',
            'amount': 1500000,
            'category': 'Investasi',
            'date': '2025-01-16T10:00:00'
        }
        
        response = client.put('/api/finance/transactions/nonexistent_id',
                            json=update_data,
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'


class TestTransactionDelete:
    """Test transaction deletion"""
    
    def test_delete_transaction(self, client, clean_db, auth_headers):
        """Test deleting a transaction"""
        # Create a transaction
        create_response = client.post('/api/finance/transactions',
                                     json={
                                         'type': 'income',
                                         'amount': 1000000,
                                         'category': 'Penjualan',
                                         'date': '2025-01-15T10:00:00'
                                     },
                                     headers=auth_headers)
        transaction_id = create_response.get_json()['transaction']['id']
        
        # Delete the transaction
        response = client.delete(f'/api/finance/transactions/{transaction_id}',
                               headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        
        # Verify it's deleted
        get_response = client.get(f'/api/finance/transactions/{transaction_id}',
                                 headers=auth_headers)
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_transaction(self, client, clean_db, auth_headers):
        """Test deleting a transaction that doesn't exist"""
        response = client.delete('/api/finance/transactions/nonexistent_id',
                               headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 404
        assert data['status'] == 'error'


class TestFinancialSummary:
    """Test financial summary endpoints"""
    
    def test_get_summary(self, client, clean_db, auth_headers):
        """Test getting financial summary"""
        # Create some transactions
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 2000000, 'category': 'Penjualan', 'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        client.post('/api/finance/transactions',
                   json={'type': 'expense', 'amount': 500000, 'category': 'Bahan Baku', 'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        
        response = client.get('/api/finance/summary', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'summary' in data
        assert 'total_income' in data['summary']
        assert 'total_expense' in data['summary']
        assert 'balance' in data['summary']
    
    def test_get_categories(self, client, clean_db):
        """Test getting available categories"""
        response = client.get('/api/finance/categories')
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'categories' in data
        assert 'income' in data['categories']
        assert 'expense' in data['categories']

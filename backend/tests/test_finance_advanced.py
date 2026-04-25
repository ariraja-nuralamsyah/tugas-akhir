"""
Advanced Finance Tests
Additional tests for finance service to increase coverage
"""
import pytest
from datetime import datetime, timedelta


class TestFinanceSummaryAdvanced:
    """Test advanced financial summary features"""
    
    def test_get_summary_with_date_filter(self, client, clean_db, auth_headers):
        """Test getting summary with date range"""
        # Create transactions
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 1000000, 'category': 'Penjualan', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        
        response = client.get('/api/finance/summary?start_date=2025-01-01&end_date=2025-12-31',
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'summary' in data
    
    def test_get_summary_by_period_daily(self, client, clean_db, auth_headers):
        """Test getting daily summary"""
        response = client.get('/api/finance/summary/daily', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_get_summary_by_period_weekly(self, client, clean_db, auth_headers):
        """Test getting weekly summary"""
        response = client.get('/api/finance/summary/weekly', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_get_summary_by_period_monthly(self, client, clean_db, auth_headers):
        """Test getting monthly summary"""
        response = client.get('/api/finance/summary/monthly', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_get_summary_by_period_yearly(self, client, clean_db, auth_headers):
        """Test getting yearly summary"""
        response = client.get('/api/finance/summary/yearly', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_get_summary_by_period_invalid(self, client, clean_db, auth_headers):
        """Test getting summary with invalid period"""
        response = client.get('/api/finance/summary/invalid_period', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'


class TestFinanceTrends:
    """Test financial trends"""
    
    def test_get_trends_default(self, client, clean_db, auth_headers):
        """Test getting trends with default parameters"""
        response = client.get('/api/finance/trends', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'trends' in data
    
    def test_get_trends_monthly(self, client, clean_db, auth_headers):
        """Test getting monthly trends"""
        response = client.get('/api/finance/trends?period_type=monthly&count=6',
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_get_trends_weekly(self, client, clean_db, auth_headers):
        """Test getting weekly trends"""
        response = client.get('/api/finance/trends?period_type=weekly&count=4',
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'


class TestFinanceStatistics:
    """Test financial statistics"""
    
    def test_get_statistics(self, client, clean_db, auth_headers):
        """Test getting overall statistics"""
        # Create some transactions
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 2000000, 'category': 'Penjualan', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        client.post('/api/finance/transactions',
                   json={'type': 'expense', 'amount': 500000, 'category': 'Bahan Baku', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        
        response = client.get('/api/finance/statistics', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'statistics' in data


class TestTransactionFiltering:
    """Test transaction filtering"""
    
    def test_filter_by_category(self, client, clean_db, auth_headers):
        """Test filtering transactions by category"""
        # Create transactions
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 1000000, 'category': 'Penjualan', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 500000, 'category': 'Investasi', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        
        response = client.get('/api/finance/transactions?category=Penjualan',
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert all(t['category'] == 'Penjualan' for t in data['transactions'])
    
    def test_filter_by_date_range(self, client, clean_db, auth_headers):
        """Test filtering transactions by date range"""
        response = client.get('/api/finance/transactions?start_date=2025-01-01&end_date=2025-12-31',
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_filter_combined(self, client, clean_db, auth_headers):
        """Test filtering with multiple parameters"""
        response = client.get('/api/finance/transactions?type=income&category=Penjualan&start_date=2025-01-01',
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'


class TestTransactionEdgeCases:
    """Test transaction edge cases"""
    
    def test_create_transaction_with_large_amount(self, client, clean_db, auth_headers):
        """Test creating transaction with very large amount"""
        transaction_data = {
            'type': 'income',
            'amount': 999999999999,
            'category': 'Penjualan',
            'date': '2025-01-15T10:00:00'
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 201
        assert data['status'] == 'success'
    
    def test_create_transaction_with_zero_amount(self, client, clean_db, auth_headers):
        """Test creating transaction with zero amount"""
        transaction_data = {
            'type': 'income',
            'amount': 0,
            'category': 'Penjualan',
            'date': '2025-01-15T10:00:00'
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'
    
    def test_update_transaction_change_type(self, client, clean_db, auth_headers):
        """Test updating transaction type"""
        # Create transaction
        create_response = client.post('/api/finance/transactions',
                                     json={'type': 'income', 'amount': 1000000, 
                                          'category': 'Penjualan', 'date': '2025-01-15T10:00:00'},
                                     headers=auth_headers)
        transaction_id = create_response.get_json()['transaction']['id']
        
        # Update to expense
        update_data = {
            'type': 'expense',
            'amount': 1000000,
            'category': 'Bahan Baku',
            'date': '2025-01-15T10:00:00'
        }
        
        response = client.put(f'/api/finance/transactions/{transaction_id}',
                            json=update_data,
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert data['transaction']['type'] == 'expense'

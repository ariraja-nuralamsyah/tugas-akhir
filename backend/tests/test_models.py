"""
Model Tests
Tests for data models and validation
"""
import pytest
from datetime import datetime


class TestUserModel:
    """Test user model operations"""
    
    def test_user_email_case_insensitive(self, client, clean_db):
        """Test that email is case insensitive"""
        user_data = {
            'name': 'Test User',
            'email': 'TEST@EXAMPLE.COM',
            'password': 'SecurePass123!',
            'business_name': 'Test Business',
            'business_type': 'Retail'
        }
        
        response = client.post('/api/auth/register', json=user_data)
        assert response.status_code == 201
        
        # Try to register with lowercase
        user_data['email'] = 'test@example.com'
        response2 = client.post('/api/auth/register', json=user_data)
        assert response2.status_code == 400


class TestTransactionModel:
    """Test transaction model operations"""
    
    def test_transaction_with_description(self, client, clean_db, auth_headers):
        """Test creating transaction with description"""
        transaction_data = {
            'type': 'income',
            'amount': 1000000,
            'category': 'Penjualan',
            'date': '2025-01-15T10:00:00',
            'description': 'Penjualan produk A ke customer B'
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 201
        assert data['transaction']['description'] == transaction_data['description']
    
    def test_transaction_without_description(self, client, clean_db, auth_headers):
        """Test creating transaction without description"""
        transaction_data = {
            'type': 'income',
            'amount': 1000000,
            'category': 'Penjualan',
            'date': '2025-01-15T10:00:00'
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 201
        assert data['status'] == 'success'
    
    def test_transaction_date_formats(self, client, clean_db, auth_headers):
        """Test different date formats"""
        # ISO format
        transaction_data = {
            'type': 'income',
            'amount': 1000000,
            'category': 'Penjualan',
            'date': datetime.now().isoformat()
        }
        
        response = client.post('/api/finance/transactions',
                             json=transaction_data,
                             headers=auth_headers)
        assert response.status_code == 201
    
    def test_transaction_categories_income(self, client, clean_db, auth_headers):
        """Test all income categories"""
        categories = ['Penjualan', 'Investasi', 'Lainnya']
        
        for category in categories:
            transaction_data = {
                'type': 'income',
                'amount': 1000000,
                'category': category,
                'date': '2025-01-15T10:00:00'
            }
            
            response = client.post('/api/finance/transactions',
                                 json=transaction_data,
                                 headers=auth_headers)
            assert response.status_code == 201
    
    def test_transaction_categories_expense(self, client, clean_db, auth_headers):
        """Test all expense categories"""
        categories = ['Bahan Baku', 'Gaji', 'Sewa', 'Marketing', 'Operasional', 'Lainnya']
        
        for category in categories:
            transaction_data = {
                'type': 'expense',
                'amount': 500000,
                'category': category,
                'date': '2025-01-15T10:00:00'
            }
            
            response = client.post('/api/finance/transactions',
                                 json=transaction_data,
                                 headers=auth_headers)
            assert response.status_code == 201


class TestDataValidation:
    """Test data validation"""
    
    def test_email_validation_formats(self, client, clean_db):
        """Test various email formats"""
        invalid_emails = [
            'notanemail',
            '@example.com',
            'user@',
            'user @example.com',
            'user@example',
        ]
        
        for email in invalid_emails:
            user_data = {
                'name': 'Test User',
                'email': email,
                'password': 'SecurePass123!',
                'business_name': 'Test Business',
                'business_type': 'Retail'
            }
            
            response = client.post('/api/auth/register', json=user_data)
            assert response.status_code == 400
    
    def test_password_validation(self, client, clean_db):
        """Test password validation rules"""
        weak_passwords = [
            '123',
            'abc',
        ]
        
        for idx, password in enumerate(weak_passwords):
            user_data = {
                'name': 'Test User',
                'email': f'test{idx}weak@example.com',
                'password': password,
                'business_name': 'Test Business',
                'business_type': 'Retail'
            }
            
            response = client.post('/api/auth/register', json=user_data)
            assert response.status_code == 400
    
    def test_amount_validation(self, client, clean_db, auth_headers):
        """Test amount validation"""
        invalid_amounts = [-1000, 0, -0.01]
        
        for amount in invalid_amounts:
            transaction_data = {
                'type': 'income',
                'amount': amount,
                'category': 'Penjualan',
                'date': '2025-01-15T10:00:00'
            }
            
            response = client.post('/api/finance/transactions',
                                 json=transaction_data,
                                 headers=auth_headers)
            assert response.status_code == 400


class TestBusinessTypes:
    """Test business type validation"""
    
    def test_valid_business_types(self, client, clean_db):
        """Test all valid business types"""
        business_types = ['Retail', 'Wholesale', 'Manufacturing', 'Service', 'F&B', 'Other']
        
        for idx, biz_type in enumerate(business_types):
            user_data = {
                'name': f'Test User {idx}',
                'email': f'test{idx}@example.com',
                'password': 'SecurePass123!',
                'business_name': f'Test Business {idx}',
                'business_type': biz_type
            }
            
            response = client.post('/api/auth/register', json=user_data)
            assert response.status_code == 201

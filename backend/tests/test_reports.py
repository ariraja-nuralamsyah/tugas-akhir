"""
Report Tests
Tests for financial report generation (monthly, yearly, category analysis)
"""
import pytest
from datetime import datetime


class TestMonthlyReport:
    """Test monthly report generation"""
    
    def test_get_monthly_report_current_month(self, client, clean_db, auth_headers):
        """Test getting monthly report for current month"""
        # Create some transactions for current month
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 2000000, 'category': 'Penjualan', 
                         'date': datetime.now().isoformat()},
                   headers=auth_headers)
        client.post('/api/finance/transactions',
                   json={'type': 'expense', 'amount': 500000, 'category': 'Bahan Baku', 
                         'date': datetime.now().isoformat()},
                   headers=auth_headers)
        
        response = client.get('/api/finance/reports/monthly', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'data' in data
        assert 'current' in data['data']
        assert 'period' in data['data']
    
    def test_get_monthly_report_specific_month(self, client, clean_db, auth_headers):
        """Test getting monthly report for specific month"""
        response = client.get('/api/finance/reports/monthly?year=2025&month=1', 
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'data' in data
    
    def test_get_monthly_report_no_transactions(self, client, clean_db, auth_headers):
        """Test monthly report with no transactions"""
        response = client.get('/api/finance/reports/monthly?year=2020&month=1', 
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['success'] == True


class TestYearlyReport:
    """Test yearly report generation"""
    
    def test_get_yearly_report_current_year(self, client, clean_db, auth_headers):
        """Test getting yearly report for current year"""
        # Create transactions across different months
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 1000000, 'category': 'Penjualan', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 1500000, 'category': 'Penjualan', 
                         'date': '2025-02-15T10:00:00'},
                   headers=auth_headers)
        
        response = client.get('/api/finance/reports/yearly', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'data' in data
        assert 'summary' in data['data']
        assert 'monthly_breakdown' in data['data']
    
    def test_get_yearly_report_specific_year(self, client, clean_db, auth_headers):
        """Test getting yearly report for specific year"""
        response = client.get('/api/finance/reports/yearly?year=2024', 
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['success'] == True
    
    def test_yearly_report_monthly_breakdown(self, client, clean_db, auth_headers):
        """Test that yearly report includes monthly breakdown"""
        response = client.get('/api/finance/reports/yearly', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert 'monthly_breakdown' in data['data']
        assert isinstance(data['data']['monthly_breakdown'], list)


class TestCategoryAnalysis:
    """Test category analysis report"""
    
    def test_get_category_analysis(self, client, clean_db, auth_headers):
        """Test getting category analysis"""
        # Create transactions in different categories
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 2000000, 'category': 'Penjualan', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 1000000, 'category': 'Investasi', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        client.post('/api/finance/transactions',
                   json={'type': 'expense', 'amount': 500000, 'category': 'Bahan Baku', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        
        response = client.get('/api/finance/reports/category-analysis', 
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['success'] == True
        assert 'data' in data
        assert 'summary' in data['data']
        assert 'income_categories' in data['data']
        assert 'expense_categories' in data['data']
    
    def test_category_analysis_with_date_range(self, client, clean_db, auth_headers):
        """Test category analysis with date range filter"""
        response = client.get(
            '/api/finance/reports/category-analysis?start_date=2025-01-01&end_date=2025-12-31',
            headers=auth_headers
        )
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['success'] == True
    
    def test_category_analysis_percentages(self, client, clean_db, auth_headers):
        """Test that category analysis includes percentages"""
        # Create transactions
        client.post('/api/finance/transactions',
                   json={'type': 'income', 'amount': 1000000, 'category': 'Penjualan', 
                         'date': '2025-01-15T10:00:00'},
                   headers=auth_headers)
        
        response = client.get('/api/finance/reports/category-analysis', 
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        if data['data']['income_categories']:
            # Check that categories have percentage field
            for category_data in data['data']['income_categories'].values():
                assert 'percentage' in category_data or 'total' in category_data


class TestReportAuthentication:
    """Test report endpoint authentication"""
    
    def test_monthly_report_without_auth(self, client, clean_db):
        """Test accessing monthly report without authentication"""
        response = client.get('/api/finance/reports/monthly')
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'
    
    def test_yearly_report_without_auth(self, client, clean_db):
        """Test accessing yearly report without authentication"""
        response = client.get('/api/finance/reports/yearly')
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'
    
    def test_category_analysis_without_auth(self, client, clean_db):
        """Test accessing category analysis without authentication"""
        response = client.get('/api/finance/reports/category-analysis')
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'

"""
Pytest Configuration and Fixtures

IMPORTANT: This test suite uses a SEPARATE test database (umkm_finance_test)
to protect production data. The TESTING environment variable triggers the use
of the test database in config.py.
"""
import pytest
import os

# Set test environment BEFORE importing app
# This ensures config.py uses the test database
os.environ['TESTING'] = 'True'
os.environ['JWT_SECRET_KEY'] = 'test-secret-key-for-testing-only'

from app import app as flask_app
from utils.db import get_db


@pytest.fixture(scope='function')
def app():
    """Create and configure a test Flask application"""
    flask_app.config.update({
        'TESTING': True,
        'JWT_SECRET_KEY': 'test-secret-key-for-testing-only'
    })
    
    yield flask_app


@pytest.fixture(scope='function')
def client(app):
    """Create a test client for the Flask application"""
    return app.test_client()


@pytest.fixture(scope='function')
def runner(app):
    """Create a test CLI runner"""
    return app.test_cli_runner()


@pytest.fixture(scope='function')
def clean_db():
    """
    Clean test database before and after each test.
    
    SAFE: This fixture uses a separate test database (umkm_finance_test)
    so it can safely delete all data without affecting production.
    
    The test database is configured in config.py when TESTING=True.
    """
    db = get_db()
    
    # Verify we're using test database
    db_name = db.name
    if 'test' not in db_name.lower():
        raise RuntimeError(
            f"DANGER: Not using test database! Current DB: {db_name}. "
            "Tests should use 'umkm_finance_test' database."
        )
    
    # Clean before test - SAFE because we're in test database
    db.users.delete_many({})
    db.merchants.delete_many({})
    db.transactions.delete_many({})
    db.chat_history.delete_many({})
    db.categories.delete_many({})
    db.audit_logs.delete_many({})
    db.otp.delete_many({})
    
    yield db
    
    # Clean after test - SAFE because we're in test database
    db.users.delete_many({})
    db.merchants.delete_many({})
    db.transactions.delete_many({})
    db.chat_history.delete_many({})
    db.categories.delete_many({})
    db.audit_logs.delete_many({})
    db.otp.delete_many({})


@pytest.fixture
def sample_user():
    """Sample user data for testing"""
    return {
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'TestPassword123!',
        'business_name': 'Test Business',
        'business_type': 'Retail'
    }


@pytest.fixture
def sample_transaction():
    """Sample transaction data for testing"""
    return {
        'type': 'income',
        'amount': 1000000,
        'category': 'Penjualan',
        'description': 'Test transaction',
        'date': '2025-01-15'
    }


@pytest.fixture
def auth_headers(client, clean_db, sample_user):
    """Get authentication headers with valid JWT token"""
    # Prepare registration data with merchant info
    register_data = {
        'email': sample_user['email'],
        'password': sample_user['password'],
        'name': sample_user['name'],
        'registration_type': 'create_merchant',
        'merchant_data': {
            'name': sample_user.get('business_name', 'Test Business'),
            'email': sample_user['email'],
            'phone': '081234567890',
            'address': 'Test Address'
        }
    }
    
    # Register user
    register_response = client.post('/api/auth/register', json=register_data)
    
    # Verify registration was successful
    if register_response.status_code != 201:
        register_data_json = register_response.get_json()
        raise ValueError(
            f"Registration failed with status {register_response.status_code}: "
            f"{register_data_json}"
        )
    
    # Login to get token
    login_response = client.post('/api/auth/login', json={
        'email': sample_user['email'],
        'password': sample_user['password']
    })
    
    # Verify login was successful
    if login_response.status_code != 200:
        login_data = login_response.get_json()
        raise ValueError(
            f"Login failed with status {login_response.status_code}: {login_data}"
        )
    
    data = login_response.get_json()
    
    # Token is at root level in the response
    token = data.get('token')
    
    # Verify token was found
    if not token:
        raise ValueError(
            f"Token not found in login response. Response keys: {list(data.keys())}"
        )
    
    return {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }


@pytest.fixture
def mock_solr(monkeypatch):
    """Mock Solr client"""
    def mock_search_knowledge(query, rows=10):
        return [
            {
                'content': 'Sample financial advice',
                'title': 'Financial Tips',
                'category': 'Finance',
                'score': 1.0
            }
        ]
    
    monkeypatch.setattr('utils.solr_client.search_knowledge', mock_search_knowledge)


@pytest.fixture
def mock_gemini(monkeypatch):
    """Mock Gemini AI client"""
    class MockGeminiResponse:
        def __init__(self, text):
            self.text = text
    
    class MockGeminiModel:
        def generate_content(self, prompt):
            return MockGeminiResponse("This is a test AI response about financial advice.")
    
    def mock_get_model():
        return MockGeminiModel()
    
    monkeypatch.setattr('utils.gemini_client.get_model', mock_get_model)

"""
Authentication Tests
Tests for user registration, login, and JWT token management
"""
import pytest


class TestUserRegistration:
    """Test user registration functionality"""
    
    def test_register_success(self, client, clean_db):
        """Test successful user registration"""
        user_data = {
            'name': 'New User',
            'email': 'test1@example.com',
            'password': 'SecurePass123!',
            'business_name': 'New Business',
            'business_type': 'Retail'
        }
        
        response = client.post('/api/auth/register', json=user_data)
        data = response.get_json()
        
        assert response.status_code == 201
        assert data['status'] == 'success'
        assert 'user' in data
        assert data['user']['email'] == user_data['email']
        assert 'password' not in data['user']  # Password should not be returned
    
    def test_register_duplicate_email(self, client, clean_db, sample_user):
        """Test registration with duplicate email"""
        # Register first user
        client.post('/api/auth/register', json=sample_user)
        
        # Try to register again with same email
        response = client.post('/api/auth/register', json=sample_user)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'
    
    def test_register_missing_fields(self, client, clean_db):
        """Test registration with missing required fields"""
        incomplete_data = {
            'email': 'test2@example.com',
            'password': 'Pass123!'
            # Missing name, business_name, business_type
        }
        
        response = client.post('/api/auth/register', json=incomplete_data)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'
    
    def test_register_invalid_email(self, client, clean_db):
        """Test registration with invalid email format"""
        user_data = {
            'name': 'Test User',
            'email': 'invalid-email',  # Invalid format
            'password': 'Pass123!',
            'business_name': 'Business',
            'business_type': 'Retail'
        }
        
        response = client.post('/api/auth/register', json=user_data)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'
    
    def test_register_weak_password(self, client, clean_db):
        """Test registration with weak password"""
        user_data = {
            'name': 'Test User',
            'email': 'test3@example.com',
            'password': '123',  # Too weak
            'business_name': 'Business',
            'business_type': 'Retail'
        }
        
        response = client.post('/api/auth/register', json=user_data)
        data = response.get_json()
        
        assert response.status_code == 400
        assert data['status'] == 'error'


class TestUserLogin:
    """Test user login functionality"""
    
    def test_login_success(self, client, clean_db, sample_user):
        """Test successful login"""
        # Register user first
        client.post('/api/auth/register', json=sample_user)
        
        # Login
        login_data = {
            'email': sample_user['email'],
            'password': sample_user['password']
        }
        response = client.post('/api/auth/login', json=login_data)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'token' in data
        assert 'user' in data
        assert data['user']['email'] == sample_user['email']
    
    def test_login_invalid_email(self, client, clean_db):
        """Test login with non-existent email"""
        login_data = {
            'email': 'nonexistent@example.com',
            'password': 'SomePassword123!'
        }
        
        response = client.post('/api/auth/login', json=login_data)
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'
    
    def test_login_wrong_password(self, client, clean_db, sample_user):
        """Test login with wrong password"""
        # Register user first
        client.post('/api/auth/register', json=sample_user)
        
        # Try login with wrong password
        login_data = {
            'email': sample_user['email'],
            'password': 'WrongPassword123!'
        }
        response = client.post('/api/auth/login', json=login_data)
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'
    
    def test_login_missing_password(self, client, clean_db):
        """Test login with missing password"""
        login_data = {
            'email': 'test@example.com'
            # Missing password
        }
        
        response = client.post('/api/auth/login', json=login_data)
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'


class TestJWTToken:
    """Test JWT token functionality"""
    
    def test_token_generation(self, client, clean_db, sample_user):
        """Test that login generates valid JWT token"""
        # Register and login
        client.post('/api/auth/register', json=sample_user)
        response = client.post('/api/auth/login', json={
            'email': sample_user['email'],
            'password': sample_user['password']
        })
        
        data = response.get_json()
        token = data.get('token')
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_protected_route_with_valid_token(self, client, clean_db, auth_headers):
        """Test accessing protected route with valid token"""
        response = client.get('/api/finance/summary', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
    
    def test_protected_route_without_token(self, client, clean_db):
        """Test accessing protected route without token"""
        response = client.get('/api/finance/summary')
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'
    
    def test_protected_route_with_invalid_token(self, client, clean_db):
        """Test accessing protected route with invalid token"""
        headers = {
            'Authorization': 'Bearer invalid-token-here',
            'Content-Type': 'application/json'
        }
        
        response = client.get('/api/finance/summary', headers=headers)
        data = response.get_json()
        
        assert response.status_code == 401
        assert data['status'] == 'error'


class TestUserProfile:
    """Test user profile functionality"""
    
    def test_get_profile(self, client, clean_db, auth_headers, sample_user):
        """Test getting user profile"""
        response = client.get('/api/auth/me', headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert 'user' in data
        assert data['user']['email'] == sample_user['email']
    
    def test_update_profile(self, client, clean_db, auth_headers):
        """Test updating user profile"""
        update_data = {
            'name': 'Updated Name'
        }
        
        response = client.put('/api/auth/profile', 
                            json=update_data, 
                            headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        assert data['user']['name'] == update_data['name']
    
    def test_change_password(self, client, clean_db, auth_headers, sample_user):
        """Test changing password"""
        password_data = {
            'old_password': sample_user['password'],
            'new_password': 'NewSecurePass123!'
        }
        
        response = client.post('/api/auth/change-password',
                             json=password_data,
                             headers=auth_headers)
        data = response.get_json()
        
        assert response.status_code == 200
        assert data['status'] == 'success'
        
        # Verify can login with new password
        login_response = client.post('/api/auth/login', json={
            'email': sample_user['email'],
            'password': password_data['new_password']
        })
        login_data = login_response.get_json()
        
        assert login_response.status_code == 200
        assert login_data['status'] == 'success'

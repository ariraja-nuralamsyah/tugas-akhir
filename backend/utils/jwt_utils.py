"""
JWT Utilities
Handles JWT token generation, verification, and authentication decorators
"""

from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import create_access_token, verify_jwt_in_request, get_jwt_identity, get_jwt
from datetime import timedelta
from config import Config
from bson import ObjectId

def generate_token(user_id, role=None, merchant_id=None, name=None):
    """
    Generate JWT access token for user with role, merchant_id, and name
    
    Args:
        user_id: User ID to encode in token
        role: User role (super_admin, admin_merchant, accountant_merchant)
        merchant_id: Merchant ID (None for super_admin)
        name: User name for audit trail
    
    Returns:
        JWT token string
    """
    expires = timedelta(seconds=Config.JWT_ACCESS_TOKEN_EXPIRES)
    
    # Additional claims for role, merchant_id, and name
    additional_claims = {}
    if role:
        additional_claims['role'] = role
    if merchant_id:
        additional_claims['merchant_id'] = str(merchant_id)
    if name:
        additional_claims['name'] = name
    
    token = create_access_token(
        identity=str(user_id),
        expires_delta=expires,
        additional_claims=additional_claims
    )
    return token

def token_required(f):
    """
    Decorator to protect routes with JWT authentication
    Also attaches user data to request object for RBAC decorators
    
    Usage:
        @app.route('/protected')
        @token_required
        def protected_route():
            user_id = get_current_user_id()
            return {'user_id': user_id}
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            # Verify JWT token in request
            verify_jwt_in_request()
            
            # Attach user data to request for RBAC decorators
            user_data = get_current_user_data()
            if user_data:
                request.user = user_data
            
            return f(*args, **kwargs)
        
        except Exception as e:
            error_message = str(e)
            
            # Provide user-friendly error messages in Indonesian
            if "expired" in error_message.lower():
                return jsonify({
                    'status': 'error',
                    'message': 'Token sudah kadaluarsa. Silakan login kembali.'
                }), 401
            
            elif "invalid" in error_message.lower() or "signature" in error_message.lower():
                return jsonify({
                    'status': 'error',
                    'message': 'Token tidak valid. Silakan login kembali.'
                }), 401
            
            elif "missing" in error_message.lower() or "not found" in error_message.lower():
                return jsonify({
                    'status': 'error',
                    'message': 'Token tidak ditemukan. Silakan login terlebih dahulu.'
                }), 401
            
            else:
                return jsonify({
                    'status': 'error',
                    'message': 'Autentikasi gagal. Silakan login kembali.'
                }), 401
    
    return decorated

def get_current_user_id():
    """
    Get current user ID from JWT token
    
    Returns:
        User ID string or None if not authenticated
    """
    try:
        return get_jwt_identity()
    except Exception:
        return None

def get_current_user_role():
    """
    Get current user role from JWT token
    
    Returns:
        User role string or None if not authenticated
    """
    try:
        claims = get_jwt()
        return claims.get('role')
    except Exception:
        return None

def get_current_user_merchant_id():
    """
    Get current user merchant_id from JWT token
    
    Returns:
        Merchant ID string or None if not authenticated or super_admin
    """
    try:
        claims = get_jwt()
        merchant_id = claims.get('merchant_id')
        return ObjectId(merchant_id) if merchant_id else None
    except Exception:
        return None

def get_current_user_data():
    """
    Get current user data from JWT token
    
    Returns:
        dict with _id, role, merchant_id, and name or None if not authenticated
    """
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        
        merchant_id = claims.get('merchant_id')
        
        return {
            '_id': user_id,
            'role': claims.get('role'),
            'merchant_id': ObjectId(merchant_id) if merchant_id else None,
            'name': claims.get('name', 'Unknown User')
        }
    except Exception:
        return None

# Alias for backward compatibility
get_current_user = get_current_user_data

def optional_token():
    """
    Decorator for routes that optionally use JWT authentication
    If token is present and valid, user_id will be available
    If token is missing or invalid, route still executes but user_id will be None
    
    Usage:
        @app.route('/optional')
        @optional_token
        def optional_route():
            user_id = get_current_user_id()
            if user_id:
                return {'message': 'Authenticated', 'user_id': user_id}
            else:
                return {'message': 'Not authenticated'}
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            try:
                verify_jwt_in_request(optional=True)
            except Exception:
                pass  # Ignore errors for optional authentication
            
            return f(*args, **kwargs)
        
        return decorated
    
    return decorator

def validate_token_in_request():
    """
    Validate JWT token in current request
    
    Returns:
        (is_valid, user_id or error_message)
    """
    try:
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        return True, user_id
    
    except Exception as e:
        error_message = str(e)
        
        if "expired" in error_message.lower():
            return False, "Token sudah kadaluarsa"
        elif "invalid" in error_message.lower():
            return False, "Token tidak valid"
        elif "missing" in error_message.lower():
            return False, "Token tidak ditemukan"
        else:
            return False, "Autentikasi gagal"

def extract_token_from_header():
    """
    Extract JWT token from Authorization header
    
    Returns:
        Token string or None
    """
    auth_header = request.headers.get('Authorization', '')
    
    if auth_header.startswith('Bearer '):
        return auth_header.split(' ')[1]
    
    return None

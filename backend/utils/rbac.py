"""
RBAC (Role-Based Access Control) Utilities
Handles role and permission management for the application
"""
from functools import wraps
from flask import request, jsonify
from bson import ObjectId

# Role Permissions Mapping
ROLE_PERMISSIONS = {
    'super_admin': [
        'merchant:create',
        'merchant:read',
        'merchant:update',
        'merchant:delete',
        'category:create',
        'category:read',
        'category:update',
        'category:delete',
        'user:manage',
    ],
    'admin_merchant': [
        'transaction:create',
        'transaction:read',
        'transaction:update',
        'transaction:delete',
        'category:create',
        'category:read',
        'category:update',
        'category:delete',
        'report:read',
        'dashboard:read',
    ],
    'accountant_merchant': [
        'transaction:create',
        'transaction:read',
        'report:read',
        'dashboard:read',
    ]
}

# Permission definitions for each role
PERMISSIONS = {
    'super_admin': [
        # Merchant Management
        'merchant:create',
        'merchant:read',
        'merchant:update',
        'merchant:delete',
        
        # Default Category Management
        'category_default:create',
        'category_default:read',
        'category_default:update',
        'category_default:delete',
        
        # User Role Management
        'user:manage_roles',
    ],
    
    'admin_merchant': [
        # Category Management (custom + toggle default)
        'category:create',
        'category:read',
        'category:update',
        'category:delete',
        'category:activate',
        'category:deactivate',
        
        # Transaction Management (full CRUD)
        'transaction:create',
        'transaction:read',
        'transaction:update',
        'transaction:delete',
        
        # Dashboard & Reports
        'dashboard:read',
        'reports:read',
        
        # User Management (read only)
        'user:read',
    ],
    
    'accountant_merchant': [
        # Transaction Management (create + read only)
        'transaction:create',
        'transaction:read',
        
        # Category (read only)
        'category:read',
        
        # Dashboard & Reports (read only)
        'dashboard:read',
        'reports:read',
    ]
}

def get_permissions(role):
    """
    Get list of permissions for a given role
    
    Args:
        role (str): User role
        
    Returns:
        list: List of permission strings
    """
    return PERMISSIONS.get(role, [])

def has_permission(user, permission):
    """
    Check if user has a specific permission
    
    Args:
        user (dict): User object with 'role' and 'permissions' fields
        permission (str): Permission to check (e.g., 'transaction:create')
        
    Returns:
        bool: True if user has permission, False otherwise
    """
    if not user:
        return False
    
    # Check in user's permissions array first
    user_permissions = user.get('permissions', [])
    
    # If no permissions array, fallback to role-based permissions
    if not user_permissions:
        role = user.get('role')
        user_permissions = PERMISSIONS.get(role, [])
    
    return permission in user_permissions

# Alias for backward compatibility
check_permission = has_permission

def has_role(user, allowed_roles):
    """
    Check if user has one of the allowed roles
    
    Args:
        user (dict): User object with 'role' field
        allowed_roles (list): List of allowed role strings
        
    Returns:
        bool: True if user has one of the allowed roles
    """
    if not user:
        return False
    
    user_role = user.get('role')
    return user_role in allowed_roles

def can_access_merchant_data(user, merchant_id):
    """
    Check if user can access data for a specific merchant
    
    Args:
        user (dict): User object with 'role' and 'merchant_id' fields
        merchant_id (ObjectId or str): Merchant ID to check access for
        
    Returns:
        bool: True if user can access merchant data
    """
    if not user:
        return False
    
    # Super admin cannot access merchant data
    if user.get('role') == 'super_admin':
        return False
    
    # Convert to ObjectId for comparison
    if isinstance(merchant_id, str):
        merchant_id = ObjectId(merchant_id)
    
    user_merchant_id = user.get('merchant_id')
    if isinstance(user_merchant_id, str):
        user_merchant_id = ObjectId(user_merchant_id)
    
    # User can only access their own merchant's data
    return user_merchant_id == merchant_id

def can_delete_category(user, category):
    """
    Check if user can delete a specific category
    
    Args:
        user (dict): User object
        category (dict): Category object with 'is_default' and 'merchant_id' fields
        
    Returns:
        bool: True if user can delete the category
    """
    if not user or not category:
        return False
    
    # Super admin can delete any category
    if user.get('role') == 'super_admin':
        return True
    
    # Admin merchant cannot delete default categories
    if user.get('role') == 'admin_merchant':
        if category.get('is_default'):
            return False
        
        # Can only delete own merchant's categories
        return can_access_merchant_data(user, category.get('merchant_id'))
    
    # Accountant cannot delete categories
    return False

def can_modify_transaction(user, transaction):
    """
    Check if user can modify (update/delete) a transaction
    
    Args:
        user (dict): User object
        transaction (dict): Transaction object with 'merchant_id' field
        
    Returns:
        bool: True if user can modify the transaction
    """
    if not user or not transaction:
        return False
    
    # Only admin_merchant can modify transactions
    if user.get('role') != 'admin_merchant':
        return False
    
    # Can only modify own merchant's transactions
    return can_access_merchant_data(user, transaction.get('merchant_id'))

# Decorators for route protection

def require_role(*allowed_roles):
    """
    Decorator to require specific role(s) for a route
    
    Usage:
        @require_role('admin_merchant', 'super_admin')
        def my_route():
            ...
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get user from request context (set by JWT middleware)
            user = getattr(request, 'user', None)
            
            if not user:
                return jsonify({'error': 'Unauthorized'}), 401
            
            if not has_role(user, allowed_roles):
                return jsonify({'error': 'Akses ditolak. Role tidak sesuai.'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def require_permission(permission):
    """
    Decorator to require specific permission for a route
    
    Usage:
        @require_permission('transaction:create')
        def create_transaction():
            ...
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get user from request context (set by JWT middleware)
            user = getattr(request, 'user', None)
            
            if not user:
                return jsonify({'error': 'Unauthorized'}), 401
            
            if not has_permission(user, permission):
                return jsonify({'error': f'Akses ditolak. Permission "{permission}" diperlukan.'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def require_merchant_access(merchant_id_param='merchant_id'):
    """
    Decorator to require access to specific merchant data
    
    Args:
        merchant_id_param (str): Name of the parameter containing merchant_id
        
    Usage:
        @require_merchant_access('merchant_id')
        def get_merchant_data(merchant_id):
            ...
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get user from request context
            user = getattr(request, 'user', None)
            
            if not user:
                return jsonify({'error': 'Unauthorized'}), 401
            
            # Get merchant_id from kwargs
            merchant_id = kwargs.get(merchant_id_param)
            
            if not merchant_id:
                return jsonify({'error': 'Merchant ID diperlukan'}), 400
            
            if not can_access_merchant_data(user, merchant_id):
                return jsonify({'error': 'Akses ditolak. Anda tidak memiliki akses ke merchant ini.'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

"""
Category Routes
API endpoints for category management
"""

from flask import Blueprint, request, jsonify
from services.category_service import CategoryService
from utils.jwt_utils import token_required, get_current_user_data

category_bp = Blueprint('category', __name__, url_prefix='/api')
category_service = CategoryService()

@category_bp.route('/categories', methods=['GET'])
@token_required
def get_categories():
    """
    Get all categories (default + merchant-specific)
    Query params:
    - type: income|expense (optional)
    - include_inactive: true|false (optional, default: false)
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        category_type = request.args.get('type')
        include_inactive = request.args.get('include_inactive', 'false').lower() == 'true'
        
        # Validate type if provided
        if category_type and category_type not in ['income', 'expense']:
            return jsonify({
                'success': False,
                'message': 'Tipe kategori harus income atau expense'
            }), 400
        
        success, result = category_service.get_categories(
            user=user,
            category_type=category_type,
            include_inactive=include_inactive
        )
        
        if success:
            return jsonify({
                'success': True,
                'data': result
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': result
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@category_bp.route('/categories/<category_id>', methods=['GET'])
@token_required
def get_category(category_id):
    """Get single category by ID"""
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        success, result = category_service.get_category_by_id(
            user=user,
            category_id=category_id
        )
        
        if success:
            return jsonify({
                'success': True,
                'data': result
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': result
            }), 404 if result == "Kategori tidak ditemukan" else 403
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@category_bp.route('/categories', methods=['POST'])
@token_required
def create_category():
    """
    Create a new category
    Super admin creates default categories
    Admin merchant creates custom categories
    Body: { name, type }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({
                'success': False,
                'message': 'Nama kategori tidak boleh kosong'
            }), 400
        
        if not data.get('type'):
            return jsonify({
                'success': False,
                'message': 'Tipe kategori tidak boleh kosong'
            }), 400
        
        if data['type'] not in ['income', 'expense']:
            return jsonify({
                'success': False,
                'message': 'Tipe kategori harus income atau expense'
            }), 400
        
        success, result = category_service.create_category(
            user=user,
            name=data['name'],
            category_type=data['type']
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Kategori berhasil dibuat',
                'data': result
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': result
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@category_bp.route('/categories/<category_id>', methods=['PUT'])
@token_required
def update_category(category_id):
    """
    Update category name
    Body: { name }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        data = request.get_json()
        
        if not data.get('name'):
            return jsonify({
                'success': False,
                'message': 'Nama kategori tidak boleh kosong'
            }), 400
        
        success, message = category_service.update_category(
            user=user,
            category_id=category_id,
            name=data['name']
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@category_bp.route('/categories/<category_id>/toggle', methods=['PATCH'])
@token_required
def toggle_category(category_id):
    """
    Toggle category active status
    Body: { is_active: true|false }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        data = request.get_json()
        
        if 'is_active' not in data:
            return jsonify({
                'success': False,
                'message': 'Field is_active tidak boleh kosong'
            }), 400
        
        if not isinstance(data['is_active'], bool):
            return jsonify({
                'success': False,
                'message': 'Field is_active harus boolean'
            }), 400
        
        success, message = category_service.toggle_category(
            user=user,
            category_id=category_id,
            is_active=data['is_active']
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@category_bp.route('/categories/<category_id>', methods=['DELETE'])
@token_required
def delete_category(category_id):
    """
    Delete a category
    Cannot delete if used in transactions
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        success, message = category_service.delete_category(
            user=user,
            category_id=category_id
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': message
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

"""
Product Routes
API endpoints for product management
"""

from flask import Blueprint, request, jsonify
from services.product_service import ProductService
from utils.jwt_utils import token_required, get_current_user_data

product_bp = Blueprint('product', __name__, url_prefix='/api')

# OPTIONS handler for CORS preflight - NO authentication required
@product_bp.route('/products', methods=['OPTIONS'])
def products_options():
    return '', 204

@product_bp.route('/products', methods=['GET'])
@token_required
def get_products():
    """
    Get all products for current merchant
    
    Query params:
        - is_active: Filter by active status (true/false)
        - search: Search by product name
    """
    try:
        # Get current user from JWT
        current_user = get_current_user_data()
        
        # Check permission
        if not ProductService.validate_permission(current_user, 'read'):
            return jsonify({
                'status': 'error',
                'message': 'Anda tidak memiliki izin untuk melihat produk'
            }), 403
        
        # Get filters from query params
        filters = {}
        
        if 'is_active' in request.args:
            filters['is_active'] = request.args.get('is_active').lower() == 'true'
        
        if 'search' in request.args:
            filters['search'] = request.args.get('search')
        
        # Get products
        products = ProductService.get_products(current_user, filters)
        
        return jsonify({
            'status': 'success',
            'data': products,
            'count': len(products)
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@product_bp.route('/products/<product_id>', methods=['OPTIONS'])
def product_detail_options(product_id):
    return '', 204

@product_bp.route('/products/<product_id>', methods=['GET'])
@token_required
def get_product(product_id):
    """Get a single product by ID"""
    try:
        # Get current user from JWT
        current_user = get_current_user_data()
        
        # Check permission
        if not ProductService.validate_permission(current_user, 'read'):
            return jsonify({
                'status': 'error',
                'message': 'Anda tidak memiliki izin untuk melihat produk'
            }), 403
        
        # Get product
        product = ProductService.get_product(product_id, current_user)
        
        return jsonify({
            'status': 'success',
            'data': product
        }), 200
        
    except ValueError as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 404
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@product_bp.route('/products', methods=['POST'])
@token_required
def create_product():
    """
    Create a new product
    
    Body:
        - name: Product name (required)
        - price: Product price (required)
        - image: Base64 encoded image (optional)
    """
    try:
        # Get current user from JWT
        current_user = get_current_user_data()
        
        # Check permission
        if not ProductService.validate_permission(current_user, 'create'):
            return jsonify({
                'status': 'error',
                'message': 'Anda tidak memiliki izin untuk menambah produk'
            }), 403
        
        # Get data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data produk tidak boleh kosong'
            }), 400
        
        # Create product
        product = ProductService.create_product(data, current_user)
        
        return jsonify({
            'status': 'success',
            'message': 'Produk berhasil ditambahkan',
            'data': product
        }), 201
        
    except ValueError as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@product_bp.route('/products/<product_id>', methods=['PUT'])
@token_required
def update_product(product_id):
    """
    Update a product
    
    Body:
        - name: Product name (optional)
        - price: Product price (optional)
        - image: Base64 encoded image (optional)
    """
    try:
        # Get current user from JWT
        current_user = get_current_user_data()
        
        # Check permission
        if not ProductService.validate_permission(current_user, 'update'):
            return jsonify({
                'status': 'error',
                'message': 'Anda tidak memiliki izin untuk mengubah produk'
            }), 403
        
        # Get data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data produk tidak boleh kosong'
            }), 400
        
        # Update product
        product = ProductService.update_product(product_id, data, current_user)
        
        return jsonify({
            'status': 'success',
            'message': 'Produk berhasil diupdate',
            'data': product
        }), 200
        
    except ValueError as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@product_bp.route('/products/<product_id>', methods=['DELETE'])
@token_required
def delete_product(product_id):
    """Delete a product"""
    try:
        # Get current user from JWT
        current_user = get_current_user_data()
        
        # Delete product (permission check inside service)
        ProductService.delete_product(product_id, current_user)
        
        return jsonify({
            'status': 'success',
            'message': 'Produk berhasil dihapus'
        }), 200
        
    except PermissionError as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 403
    except ValueError as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@product_bp.route('/products/<product_id>/toggle', methods=['OPTIONS'])
def toggle_product_options(product_id):
    return '', 204

@product_bp.route('/products/<product_id>/toggle', methods=['PUT'])
@token_required
def toggle_product_active(product_id):
    """Toggle product active status"""
    try:
        # Get current user from JWT
        current_user = get_current_user_data()
        
        # Toggle status (permission check inside service)
        product = ProductService.toggle_active(product_id, current_user)
        
        status_text = 'diaktifkan' if product['is_active'] else 'dinonaktifkan'
        
        return jsonify({
            'status': 'success',
            'message': f'Produk berhasil {status_text}',
            'data': product
        }), 200
        
    except PermissionError as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 403
    except ValueError as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

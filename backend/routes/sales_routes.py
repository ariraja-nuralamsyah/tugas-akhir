"""
Sales Routes
API endpoints for POS sales
"""

from flask import Blueprint, request, jsonify
from services.sales_service import SalesService
from utils.jwt_utils import token_required

sales_bp = Blueprint('sales', __name__)

@sales_bp.route('/sales/checkout', methods=['OPTIONS'])
def checkout_options():
    return '', 204

@sales_bp.route('/sales/checkout', methods=['POST'])
@token_required
def checkout():
    """
    Process POS checkout
    
    Body:
        - items: Array of {product_id, quantity}
    
    Returns:
        - transaction: Created transaction with details
    """
    try:
        # Get current user from JWT
        from utils.jwt_utils import get_current_user_data
        current_user = get_current_user_data()
        
        # Check permission
        if not SalesService.validate_permission(current_user, 'create'):
            return jsonify({
                'status': 'error',
                'message': 'Anda tidak memiliki izin untuk melakukan penjualan'
            }), 403
        
        # Get data from request
        data = request.get_json()
        
        if not data or 'items' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Data items wajib diisi'
            }), 400
        
        cart_items = data['items']
        
        if not isinstance(cart_items, list):
            return jsonify({
                'status': 'error',
                'message': 'Items harus berupa array'
            }), 400
        
        # Process checkout
        transaction = SalesService.process_checkout(cart_items, current_user)
        
        return jsonify({
            'status': 'success',
            'message': 'Transaksi penjualan berhasil',
            'data': transaction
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

@sales_bp.route('/transactions/<transaction_id>/details', methods=['OPTIONS'])
def transaction_details_options(transaction_id):
    return '', 204

@sales_bp.route('/transactions/<transaction_id>/details', methods=['GET'])
@token_required
def get_transaction_details(transaction_id):
    """
    Get transaction details
    
    Returns:
        - details: Array of transaction details
    """
    try:
        # Get current user from JWT
        from utils.jwt_utils import get_current_user_data
        current_user = get_current_user_data()
        
        # Check permission
        if not SalesService.validate_permission(current_user, 'read'):
            return jsonify({
                'status': 'error',
                'message': 'Anda tidak memiliki izin untuk melihat detail transaksi'
            }), 403
        
        # Get details
        details = SalesService.get_transaction_details(transaction_id, current_user)
        
        return jsonify({
            'status': 'success',
            'data': details,
            'count': len(details)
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

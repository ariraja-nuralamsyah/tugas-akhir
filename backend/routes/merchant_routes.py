"""
Merchant Routes
API endpoints for merchant management (super_admin only)
"""
from flask import Blueprint, request, jsonify
from services.merchant_service import MerchantService
from utils.jwt_utils import token_required
from utils.rbac import require_role

merchant_bp = Blueprint('merchant', __name__)
merchant_service = MerchantService()

@merchant_bp.route('/merchants', methods=['GET'])
@token_required
@require_role('super_admin')
def get_merchants():
    """
    Get all merchants
    
    Query Parameters:
        status (optional): Filter by status ('active' or 'inactive')
    
    Returns:
        200: List of merchants
        401: Unauthorized
        403: Forbidden (not super_admin)
    """
    try:
        status = request.args.get('status')
        merchants = merchant_service.get_all_merchants(status=status)
        
        return jsonify({
            'status': 'success',
            'data': merchants,
            'count': len(merchants)
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@merchant_bp.route('/merchants/<merchant_id>', methods=['GET'])
@token_required
@require_role('super_admin', 'admin_merchant')
def get_merchant(merchant_id):
    """
    Get merchant by ID
    
    Args:
        merchant_id: Merchant ID
    
    Returns:
        200: Merchant data
        404: Merchant not found
        401: Unauthorized
        403: Forbidden
    """
    try:
        merchant = merchant_service.get_merchant_by_id(merchant_id)
        
        if not merchant:
            return jsonify({
                'status': 'error',
                'message': 'Merchant tidak ditemukan'
            }), 404
        
        return jsonify({
            'status': 'success',
            'data': merchant
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@merchant_bp.route('/merchants', methods=['POST'])
@token_required
@require_role('super_admin')
def create_merchant():
    """
    Create new merchant
    
    Request Body:
        {
            "name": "Merchant Name",
            "email": "merchant@example.com",
            "phone": "081234567890",
            "address": "Merchant Address"
        }
    
    Returns:
        201: Merchant created
        400: Validation error
        401: Unauthorized
        403: Forbidden (not super_admin)
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak boleh kosong'
            }), 400
        
        merchant = merchant_service.create_merchant(data)
        
        return jsonify({
            'status': 'success',
            'message': 'Merchant berhasil dibuat',
            'data': merchant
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

@merchant_bp.route('/merchants/<merchant_id>', methods=['PUT'])
@token_required
@require_role('super_admin')
def update_merchant(merchant_id):
    """
    Update merchant
    
    Args:
        merchant_id: Merchant ID
    
    Request Body:
        {
            "name": "Updated Name",
            "email": "updated@example.com",
            "phone": "081234567890",
            "address": "Updated Address",
            "status": "active" or "inactive"
        }
    
    Returns:
        200: Merchant updated
        400: Validation error
        404: Merchant not found
        401: Unauthorized
        403: Forbidden (not super_admin)
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak boleh kosong'
            }), 400
        
        merchant = merchant_service.update_merchant(merchant_id, data)
        
        return jsonify({
            'status': 'success',
            'message': 'Merchant berhasil diupdate',
            'data': merchant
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

@merchant_bp.route('/merchants/<merchant_id>', methods=['DELETE'])
@token_required
@require_role('super_admin')
def delete_merchant(merchant_id):
    """
    Delete merchant
    
    Args:
        merchant_id: Merchant ID
    
    Returns:
        200: Merchant deleted
        400: Cannot delete (has users)
        404: Merchant not found
        401: Unauthorized
        403: Forbidden (not super_admin)
    """
    try:
        merchant_service.delete_merchant(merchant_id)
        
        return jsonify({
            'status': 'success',
            'message': 'Merchant berhasil dihapus'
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

@merchant_bp.route('/merchants/<merchant_id>/users', methods=['GET'])
@token_required
@require_role('super_admin', 'admin_merchant')
def get_merchant_users(merchant_id):
    """
    Get all users for a merchant
    
    Args:
        merchant_id: Merchant ID
    
    Returns:
        200: List of users
        401: Unauthorized
        403: Forbidden
    """
    try:
        users = merchant_service.get_merchant_users(merchant_id)
        
        return jsonify({
            'status': 'success',
            'data': users,
            'count': len(users)
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@merchant_bp.route('/merchants/<merchant_id>/toggle-status', methods=['PATCH'])
@token_required
@require_role('super_admin')
def toggle_merchant_status(merchant_id):
    """
    Toggle merchant status between active and inactive
    
    Args:
        merchant_id: Merchant ID
    
    Returns:
        200: Status toggled
        404: Merchant not found
        401: Unauthorized
        403: Forbidden (not super_admin)
    """
    try:
        merchant = merchant_service.toggle_merchant_status(merchant_id)
        
        return jsonify({
            'status': 'success',
            'message': f'Status merchant berhasil diubah menjadi {merchant["status"]}',
            'data': merchant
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

@merchant_bp.route('/merchants/<merchant_id>/statistics', methods=['GET'])
@token_required
@require_role('super_admin', 'admin_merchant')
def get_merchant_statistics(merchant_id):
    """
    Get statistics for a merchant
    
    Args:
        merchant_id: Merchant ID
    
    Returns:
        200: Merchant statistics
        401: Unauthorized
        403: Forbidden
    """
    try:
        stats = merchant_service.get_merchant_statistics(merchant_id)
        
        return jsonify({
            'status': 'success',
            'data': stats
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@merchant_bp.route('/merchants/verify-code', methods=['POST'])
def verify_merchant_code():
    """
    Verify if merchant code exists and is valid
    
    Request Body:
        {
            "merchant_code": "MRC-XXXX"
        }
    
    Returns:
        200: Code is valid with merchant data
        400: Validation error
        404: Code not found
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('merchant_code'):
            return jsonify({
                'status': 'error',
                'message': 'Kode merchant harus diisi'
            }), 400
        
        merchant_code = data['merchant_code'].strip().upper()
        
        # Find merchant by code
        merchant = merchant_service.merchants.find_one({'merchant_code': merchant_code})
        
        if not merchant:
            return jsonify({
                'status': 'error',
                'message': 'Kode merchant tidak ditemukan'
            }), 404
        
        # Check if merchant is active
        if merchant.get('status') != 'active':
            return jsonify({
                'status': 'error',
                'message': 'Merchant tidak aktif'
            }), 400
        
        # Return merchant data (without sensitive info)
        merchant_data = {
            '_id': str(merchant['_id']),
            'name': merchant['name'],
            'merchant_code': merchant['merchant_code']
        }
        
        return jsonify({
            'status': 'success',
            'message': 'Kode merchant valid',
            'data': merchant_data
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@merchant_bp.route('/merchants/<merchant_id>/pending-users', methods=['GET'])
@token_required
@require_role('admin_merchant')
def get_pending_users(merchant_id):
    """
    Get all pending users waiting for activation
    
    Args:
        merchant_id: Merchant ID
    
    Returns:
        200: List of pending users
        401: Unauthorized
        403: Forbidden (not admin_merchant)
    """
    try:
        pending_users = merchant_service.get_pending_users(merchant_id)
        
        return jsonify({
            'status': 'success',
            'data': pending_users,
            'count': len(pending_users)
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@merchant_bp.route('/merchants/<merchant_id>/users/<user_id>/activate', methods=['POST'])
@token_required
@require_role('admin_merchant')
def activate_user(merchant_id, user_id):
    """
    Activate a pending user
    
    Args:
        merchant_id: Merchant ID
        user_id: User ID to activate
    
    Returns:
        200: User activated successfully
        400: Validation error
        404: User not found
        401: Unauthorized
        403: Forbidden (not admin_merchant)
    """
    try:
        # Get current user from request object (set by @token_required decorator)
        current_user = request.user
        activated_by_id = current_user['_id']
        
        activated_user = merchant_service.activate_user(
            merchant_id,
            user_id,
            activated_by_id
        )
        
        # TODO: Send activation email here
        # from utils.email_service import send_activation_email
        # send_activation_email(activated_user['email'], activated_user['name'], merchant_name)
        
        return jsonify({
            'status': 'success',
            'message': 'User berhasil diaktivasi',
            'data': activated_user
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

@merchant_bp.route('/merchants/<merchant_id>/users/<user_id>/reject', methods=['DELETE'])
@token_required
@require_role('admin_merchant')
def reject_user(merchant_id, user_id):
    """
    Reject and delete a pending user
    
    Args:
        merchant_id: Merchant ID
        user_id: User ID to reject
    
    Returns:
        200: User rejected and deleted
        400: Validation error
        404: User not found
        401: Unauthorized
        403: Forbidden (not admin_merchant)
    """
    try:
        merchant_service.reject_user(merchant_id, user_id)
        
        return jsonify({
            'status': 'success',
            'message': 'User berhasil ditolak dan dihapus'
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

@merchant_bp.route('/merchants/<merchant_id>/regenerate-code', methods=['POST'])
@token_required
@require_role('super_admin', 'admin_merchant')
def regenerate_code(merchant_id):
    """
    Regenerate merchant code
    
    Args:
        merchant_id: Merchant ID
    
    Returns:
        200: New code generated
        400: Validation error
        404: Merchant not found
        401: Unauthorized
        403: Forbidden
    """
    try:
        merchant = merchant_service.regenerate_code(merchant_id)
        
        return jsonify({
            'status': 'success',
            'message': 'Kode merchant berhasil di-generate ulang',
            'data': merchant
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

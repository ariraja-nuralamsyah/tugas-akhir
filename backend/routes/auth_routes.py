"""
Authentication Routes
API endpoints for user authentication (register, login, profile)
"""

from flask import Blueprint, request, jsonify
from services.auth_service import AuthService
from utils.jwt_utils import token_required, get_current_user_id

# Create blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# Initialize auth service
auth_service = AuthService()

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user with two flows: create merchant or join merchant
    
    Request Body (Create Merchant):
        {
            "email": "user@example.com",
            "password": "password123",
            "name": "User Name",
            "registration_type": "create_merchant",
            "merchant_data": {
                "name": "Merchant Name",
                "email": "merchant@example.com",
                "phone": "081234567890",
                "address": "Merchant Address"
            }
        }
    
    Request Body (Join Merchant):
        {
            "email": "user@example.com",
            "password": "password123",
            "name": "User Name",
            "registration_type": "join_merchant",
            "merchant_code": "MRC-XXXX"
        }
    
    Response:
        Success (201):
        {
            "status": "success",
            "message": "Registrasi berhasil! ...",
            "user": {...},
            "merchant": {...}
        }
        
        Error (400):
        {
            "status": "error",
            "message": "Error message in Indonesian"
        }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        # Extract fields
        email = data.get('email', '').strip()
        password = data.get('password', '')
        name = data.get('name', '').strip()
        registration_type = data.get('registration_type', 'create_merchant')
        merchant_code = data.get('merchant_code')
        merchant_data = data.get('merchant_data')
        
        # Register user
        success, result = auth_service.register(
            email=email,
            password=password,
            name=name,
            registration_type=registration_type,
            merchant_code=merchant_code,
            merchant_data=merchant_data
        )
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 400
        
        # Return success response
        return jsonify({
            'status': 'success',
            'message': result['message'],
            'user': result['user'],
            'merchant': result.get('merchant')
        }), 201
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login user and get JWT token
    
    Request Body:
        {
            "email": "user@example.com",
            "password": "password123"
        }
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Login berhasil!",
            "token": "jwt_token_here",
            "user": {
                "id": "user_id",
                "email": "user@example.com",
                "name": "User Name",
                "created_at": "2025-01-03T10:00:00"
            }
        }
        
        Error (401):
        {
            "status": "error",
            "message": "Email atau password salah"
        }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        # Extract fields
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Login user
        success, result = auth_service.login(email, password)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 401
        
        # Return success response with token
        return jsonify({
            'status': 'success',
            'message': result['message'],
            'token': result['token'],
            'user': result['user']
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_profile():
    """
    Get current user profile (protected route)
    
    Headers:
        Authorization: Bearer <jwt_token>
    
    Response:
        Success (200):
        {
            "status": "success",
            "user": {
                "id": "user_id",
                "email": "user@example.com",
                "name": "User Name",
                "created_at": "2025-01-03T10:00:00"
            }
        }
        
        Error (401):
        {
            "status": "error",
            "message": "Token tidak valid"
        }
        
        Error (404):
        {
            "status": "error",
            "message": "User tidak ditemukan"
        }
    """
    try:
        # Get user ID from JWT token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User ID tidak ditemukan dalam token'
            }), 401
        
        # Get user profile
        success, result = auth_service.get_user_profile(user_id)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 404
        
        # Return user data
        return jsonify({
            'status': 'success',
            'user': result
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@auth_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile():
    """
    Update user profile (protected route)
    
    Headers:
        Authorization: Bearer <jwt_token>
    
    Request Body:
        {
            "name": "New Name"
        }
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Profil berhasil diupdate",
            "user": {
                "id": "user_id",
                "email": "user@example.com",
                "name": "New Name",
                "created_at": "2025-01-03T10:00:00"
            }
        }
    """
    try:
        # Get user ID from JWT token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User ID tidak ditemukan dalam token'
            }), 401
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        # Update profile
        success, result = auth_service.update_profile(user_id, data)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 400
        
        # Return updated user data
        return jsonify({
            'status': 'success',
            'message': 'Profil berhasil diupdate',
            'user': result
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    """
    Change user password (protected route)
    
    Headers:
        Authorization: Bearer <jwt_token>
    
    Request Body:
        {
            "old_password": "current_password",
            "new_password": "new_password"
        }
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Password berhasil diubah"
        }
    """
    try:
        # Get user ID from JWT token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User ID tidak ditemukan dalam token'
            }), 401
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        old_password = data.get('old_password', '')
        new_password = data.get('new_password', '')
        
        if not old_password or not new_password:
            return jsonify({
                'status': 'error',
                'message': 'Password lama dan password baru harus diisi'
            }), 400
        
        # Change password
        success, message = auth_service.change_password(
            user_id,
            old_password,
            new_password
        )
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        return jsonify({
            'status': 'success',
            'message': message
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@auth_bp.route('/otp/request', methods=['POST'])
@token_required
def request_otp():
    """
    Request OTP for password change (protected route)
    
    Headers:
        Authorization: Bearer <jwt_token>
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Kode OTP telah dikirim ke email Anda"
        }
        
        Error (400):
        {
            "status": "error",
            "message": "Terlalu banyak permintaan OTP. Coba lagi dalam 15 menit."
        }
    """
    try:
        from services.otp_service import otp_service
        from utils.email_sender import send_otp_email
        from utils.jwt_utils import get_current_user_id
        
        # Get current user ID from token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User tidak ditemukan'
            }), 404
        
        # Get user profile from database to get email
        success, user_data = auth_service.get_user_profile(user_id)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': 'User tidak ditemukan'
            }), 404
        
        # Generate OTP
        otp_code = otp_service.generate_otp(
            user_id,
            user_data['email'],
            'password_change'
        )
        
        # Send OTP email
        send_otp_email(
            user_data['email'],
            user_data['name'],
            otp_code
        )
        
        return jsonify({
            'status': 'success',
            'message': 'Kode OTP telah dikirim ke email Anda'
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

@auth_bp.route('/otp/verify', methods=['POST'])
@token_required
def verify_otp():
    """
    Verify OTP code WITHOUT marking as used (protected route)
    This is for validation step only. The actual marking as used happens in change-with-otp.
    
    Headers:
        Authorization: Bearer <jwt_token>
    
    Request Body:
        {
            "otp_code": "123456"
        }
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Kode OTP valid",
            "verified": true
        }
        
        Error (400):
        {
            "status": "error",
            "message": "Kode OTP salah"
        }
    """
    try:
        from services.otp_service import otp_service
        from utils.jwt_utils import get_current_user_id
        
        # Get current user ID from token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User tidak ditemukan'
            }), 404
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        otp_code = data.get('otp_code', '').strip()
        
        if not otp_code:
            return jsonify({
                'status': 'error',
                'message': 'Kode OTP diperlukan'
            }), 400
        
        # Check OTP (does NOT mark as used)
        success, message = otp_service.check_otp(
            user_id,
            otp_code,
            'password_change'
        )
        
        return jsonify({
            'status': 'success',
            'message': message,
            'verified': True
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

@auth_bp.route('/password/change-with-otp', methods=['PUT'])
@token_required
def change_password_with_otp():
    """
    Change password with OTP verification (protected route)
    
    Headers:
        Authorization: Bearer <jwt_token>
    
    Request Body:
        {
            "otp_code": "123456",
            "new_password": "new_password123"
        }
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Password berhasil diubah"
        }
        
        Error (400):
        {
            "status": "error",
            "message": "Kode OTP tidak valid atau sudah kadaluarsa"
        }
    """
    try:
        from services.otp_service import otp_service
        from utils.email_sender import send_password_changed_notification
        from utils.jwt_utils import get_current_user_id
        
        # Get current user ID from token
        user_id = get_current_user_id()
        
        if not user_id:
            return jsonify({
                'status': 'error',
                'message': 'User tidak ditemukan'
            }), 404
        
        # Get user profile from database
        success, user_data = auth_service.get_user_profile(user_id)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': 'User tidak ditemukan'
            }), 404
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        otp_code = data.get('otp_code', '').strip()
        new_password = data.get('new_password', '')
        
        if not otp_code or not new_password:
            return jsonify({
                'status': 'error',
                'message': 'Kode OTP dan password baru diperlukan'
            }), 400
        
        # Verify OTP (this will mark it as used)
        success, message = otp_service.verify_otp(
            user_id,
            otp_code,
            'password_change'
        )
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        # Change password (OTP already verified above)
        success, message = auth_service.change_password_with_otp(
            user_id,
            new_password
        )
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
        
        # Send notification email
        send_password_changed_notification(
            user_data['email'],
            user_data['name']
        )
        
        return jsonify({
            'status': 'success',
            'message': message
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout():
    """
    Logout user (protected route)
    
    Note: JWT tokens are stateless, so logout is handled client-side
    by removing the token. This endpoint is provided for consistency
    and can be used for logging purposes.
    
    Headers:
        Authorization: Bearer <jwt_token>
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Logout berhasil"
        }
    """
    try:
        # In a stateless JWT system, logout is handled client-side
        # This endpoint can be used for logging or other purposes
        
        return jsonify({
            'status': 'success',
            'message': 'Logout berhasil. Silakan hapus token dari client.'
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

"""
Authentication Service
Handles user registration, login, and authentication business logic
"""

from datetime import datetime
from bson import ObjectId
from models.user_model import UserModel
from utils.jwt_utils import generate_token
from utils.db import get_db

class AuthService:
    """Service for handling authentication operations"""
    
    def __init__(self):
        self.user_model = UserModel()
        self.db = get_db()
        self.merchants = self.db.merchants
        self.users = self.db.users
    
    def register(self, email, password, name, registration_type='create_merchant', 
                 merchant_code=None, merchant_data=None):
        """
        Register a new user with two flows: create merchant or join merchant
        
        Args:
            email: User email
            password: User password (plain text)
            name: User name
            registration_type: 'create_merchant' or 'join_merchant'
            merchant_code: Merchant code (required if join_merchant)
            merchant_data: Merchant data (required if create_merchant)
                - name: Merchant name
                - email: Merchant email
                - phone: Merchant phone (optional)
                - address: Merchant address (optional)
        
        Returns:
            (success, data or error_message)
            If success: data = {'user': user_data, 'merchant': merchant_data, 'message': success_message}
            If error: error_message = error description
        """
        # Validate registration type
        if registration_type not in ['create_merchant', 'join_merchant']:
            return False, "Tipe registrasi tidak valid"
        
        # Check if email already exists
        existing_user = self.user_model.find_by_email(email)
        if existing_user:
            return False, "Email sudah terdaftar"
        
        if registration_type == 'create_merchant':
            return self._register_create_merchant(email, password, name, merchant_data)
        else:
            return self._register_join_merchant(email, password, name, merchant_code)
    
    def _register_create_merchant(self, email, password, name, merchant_data):
        """
        Register user and create new merchant (admin flow)
        
        Args:
            email: User email
            password: User password
            name: User name
            merchant_data: Merchant information
        
        Returns:
            (success, data or error_message)
        """
        if not merchant_data:
            return False, "Data merchant harus diisi"
        
        # Validate merchant data
        if not merchant_data.get('name'):
            return False, "Nama merchant harus diisi"
        if not merchant_data.get('email'):
            return False, "Email merchant harus diisi"
        
        # Check if merchant email already exists
        existing_merchant = self.merchants.find_one({'email': merchant_data['email']})
        if existing_merchant:
            return False, "Email merchant sudah digunakan"
        
        # Import merchant service to create merchant
        from services.merchant_service import MerchantService
        merchant_service = MerchantService()
        
        try:
            # Create merchant (will auto-generate code)
            merchant = merchant_service.create_merchant(merchant_data)
            merchant_id = ObjectId(merchant['_id'])
            
            # Create user as admin_merchant (active immediately)
            hashed_password = self.user_model.hash_password(password)
            
            user_doc = {
                'email': email,
                'password': hashed_password,
                'name': name,
                'role': 'admin_merchant',
                'merchant_id': merchant_id,
                'is_active': True,
                'activation_status': 'approved',
                'activated_at': datetime.utcnow(),
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            
            result = self.users.insert_one(user_doc)
            user_doc['_id'] = str(result.inserted_id)
            user_doc['merchant_id'] = str(merchant_id)
            
            # Get user data without password
            user_data = self.user_model.get_user_data(user_doc)
            
            return True, {
                'user': user_data,
                'merchant': merchant,
                'message': f'Registrasi berhasil! Merchant "{merchant["name"]}" telah dibuat dengan kode: {merchant["merchant_code"]}'
            }
        
        except Exception as e:
            return False, str(e)
    
    def _register_join_merchant(self, email, password, name, merchant_code):
        """
        Register user to join existing merchant (pending activation)
        
        Args:
            email: User email
            password: User password
            name: User name
            merchant_code: Merchant code to join
        
        Returns:
            (success, data or error_message)
        """
        if not merchant_code:
            return False, "Kode merchant harus diisi"
        
        # Verify merchant code exists
        merchant_code = merchant_code.strip().upper()
        merchant = self.merchants.find_one({'merchant_code': merchant_code})
        
        if not merchant:
            return False, "Kode merchant tidak ditemukan"
        
        # Check if merchant is active
        if merchant.get('status') != 'active':
            return False, "Merchant tidak aktif"
        
        merchant_id = merchant['_id']
        
        # Create user as pending (inactive, no role yet)
        hashed_password = self.user_model.hash_password(password)
        
        user_doc = {
            'email': email,
            'password': hashed_password,
            'name': name,
            'role': None,  # Will be set when activated
            'merchant_id': merchant_id,
            'is_active': False,
            'activation_status': 'pending',
            'requested_at': datetime.utcnow(),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = self.users.insert_one(user_doc)
        user_doc['_id'] = str(result.inserted_id)
        user_doc['merchant_id'] = str(merchant_id)
        
        # Get user data without password
        user_data = self.user_model.get_user_data(user_doc)
        
        return True, {
            'user': user_data,
            'merchant': {
                '_id': str(merchant['_id']),
                'name': merchant['name'],
                'merchant_code': merchant['merchant_code']
            },
            'message': f'Registrasi berhasil! Akun Anda menunggu aktivasi dari admin merchant "{merchant["name"]}"'
        }
    
    def login(self, email, password):
        """
        Authenticate user and generate JWT token with role and merchant_id
        
        Args:
            email: User email
            password: User password (plain text)
        
        Returns:
            (success, data or error_message)
            If success: data = {'token': jwt_token, 'user': user_data}
            If error: error_message = error description
        """
        # Validate input
        if not email or not password:
            return False, "Email dan password harus diisi"
        
        # Find user by email
        user_doc = self.user_model.find_by_email(email)
        
        if not user_doc:
            return False, "Email atau password salah"
        
        # Verify password
        if not self.user_model.verify_password(password, user_doc['password']):
            return False, "Email atau password salah"
        
        # Check if user is active
        is_active = user_doc.get('is_active', True)  # Default True for backward compatibility
        if not is_active:
            activation_status = user_doc.get('activation_status', 'pending')
            if activation_status == 'pending':
                # Get merchant name for better error message
                merchant_id = user_doc.get('merchant_id')
                merchant_name = "merchant"
                if merchant_id:
                    merchant = self.merchants.find_one({'_id': merchant_id})
                    if merchant:
                        merchant_name = merchant.get('name', 'merchant')
                
                return False, f"Akun Anda belum diaktivasi oleh admin {merchant_name}. Silakan hubungi admin untuk aktivasi."
            else:
                return False, "Akun Anda tidak aktif. Silakan hubungi administrator."
        
        # Get role, merchant_id, and name from user document
        user_id = str(user_doc['_id'])
        role = user_doc.get('role', 'admin_merchant')  # Default to admin_merchant for backward compatibility
        merchant_id = user_doc.get('merchant_id')  # None for super_admin
        name = user_doc.get('name', 'Unknown User')
        
        # Generate JWT token with role, merchant_id, and name
        token = generate_token(user_id, role=role, merchant_id=merchant_id, name=name)
        
        # Get user data (without password)
        user_data = self.user_model.get_user_data(user_doc)
        
        return True, {
            'token': token,
            'user': user_data,
            'message': 'Login berhasil!'
        }
    
    def get_user_profile(self, user_id):
        """
        Get user profile by user ID
        
        Args:
            user_id: User ID from JWT token
        
        Returns:
            (success, user_data or error_message)
        """
        # Find user by ID
        user_doc = self.user_model.find_by_id(user_id)
        
        if not user_doc:
            return False, "User tidak ditemukan"
        
        # Get user data (without password)
        user_data = self.user_model.get_user_data(user_doc)
        
        return True, user_data
    
    def update_profile(self, user_id, update_data):
        """
        Update user profile
        
        Args:
            user_id: User ID from JWT token
            update_data: Dictionary with fields to update (name, etc.)
        
        Returns:
            (success, user_data or error_message)
        """
        # Validate user exists
        user_doc = self.user_model.find_by_id(user_id)
        if not user_doc:
            return False, "User tidak ditemukan"
        
        # Prepare update data (only allow certain fields)
        allowed_fields = ['name']
        filtered_update = {}
        
        for field in allowed_fields:
            if field in update_data:
                filtered_update[field] = update_data[field]
        
        if not filtered_update:
            return False, "Tidak ada data yang diupdate"
        
        # Validate name if provided
        if 'name' in filtered_update:
            is_valid, error = self.user_model.validate_name(filtered_update['name'])
            if not is_valid:
                return False, error
            filtered_update['name'] = filtered_update['name'].strip()
        
        # Update user
        success, message = self.user_model.update_user(user_id, filtered_update)
        
        if not success:
            return False, message
        
        # Get updated user data
        user_doc = self.user_model.find_by_id(user_id)
        user_data = self.user_model.get_user_data(user_doc)
        
        return True, user_data
    
    def change_password(self, user_id, old_password, new_password):
        """
        Change user password
        
        Args:
            user_id: User ID from JWT token
            old_password: Current password
            new_password: New password
        
        Returns:
            (success, message)
        """
        # Find user
        user_doc = self.user_model.find_by_id(user_id)
        if not user_doc:
            return False, "User tidak ditemukan"
        
        # Verify old password
        if not self.user_model.verify_password(old_password, user_doc['password']):
            return False, "Password lama salah"
        
        # Validate new password
        is_valid, error = self.user_model.validate_password(new_password)
        if not is_valid:
            return False, error
        
        # Hash new password
        hashed_password = self.user_model.hash_password(new_password)
        
        # Update password
        success, message = self.user_model.update_user(
            user_id,
            {'password': hashed_password}
        )
        
        if not success:
            return False, message
        
        return True, "Password berhasil diubah"
    
    def verify_user_exists(self, user_id):
        """
        Verify if user exists
        
        Args:
            user_id: User ID to verify
        
        Returns:
            True if user exists, False otherwise
        """
        user_doc = self.user_model.find_by_id(user_id)
        return user_doc is not None
    
    def change_password_with_otp(self, user_id, new_password):
        """
        Change user password with OTP verification (no old password required)
        
        Args:
            user_id: User ID from JWT token
            new_password: New password
        
        Returns:
            (success, message)
        """
        # Find user
        user_doc = self.user_model.find_by_id(user_id)
        if not user_doc:
            return False, "User tidak ditemukan"
        
        # Validate new password
        is_valid, error = self.user_model.validate_password(new_password)
        if not is_valid:
            return False, error
        
        # Hash new password
        hashed_password = self.user_model.hash_password(new_password)
        
        # Update password
        success, message = self.user_model.update_user(
            user_id,
            {'password': hashed_password}
        )
        
        if not success:
            return False, message
        
        return True, "Password berhasil diubah"
    
    def get_user_by_email(self, email):
        """
        Get user by email (for admin purposes)
        
        Args:
            email: User email
        
        Returns:
            (success, user_data or error_message)
        """
        user_doc = self.user_model.find_by_email(email)
        
        if not user_doc:
            return False, "User tidak ditemukan"
        
        user_data = self.user_model.get_user_data(user_doc)
        return True, user_data

"""
Merchant Service
Handles business logic for merchant management
"""
from datetime import datetime
from bson import ObjectId
from utils.db import get_db
from utils.merchant_code import generate_merchant_code, regenerate_merchant_code

class MerchantService:
    """Service class for merchant operations"""
    
    def __init__(self):
        self.db = get_db()
        self.merchants = self.db.merchants
        self.users = self.db.users
    
    def get_all_merchants(self, status=None):
        """
        Get all merchants with optional status filter
        
        Args:
            status (str, optional): Filter by status ('active' or 'inactive')
            
        Returns:
            list: List of merchant documents
        """
        query = {}
        if status:
            query['status'] = status
        
        merchants = list(self.merchants.find(query).sort('created_at', -1))
        
        # Convert ObjectId to string for JSON serialization
        for merchant in merchants:
            merchant['_id'] = str(merchant['_id'])
        
        return merchants
    
    def get_merchant_by_id(self, merchant_id):
        """
        Get merchant by ID
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            
        Returns:
            dict: Merchant document or None if not found
        """
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        
        merchant = self.merchants.find_one({'_id': merchant_id})
        
        if merchant:
            merchant['_id'] = str(merchant['_id'])
        
        return merchant
    
    def create_merchant(self, data):
        """
        Create new merchant
        
        Args:
            data (dict): Merchant data
                - name (str): Merchant name
                - email (str): Merchant email
                - phone (str): Merchant phone
                - address (str): Merchant address
                
        Returns:
            dict: Created merchant document
            
        Raises:
            ValueError: If validation fails
        """
        # Validate required fields
        required_fields = ['name', 'email']
        for field in required_fields:
            if not data.get(field):
                raise ValueError(f'{field} wajib diisi')
        
        # Check if email already exists
        existing = self.merchants.find_one({'email': data['email']})
        if existing:
            raise ValueError('Email sudah digunakan oleh merchant lain')
        
        # Generate unique merchant code
        merchant_code = generate_merchant_code()
        
        # Prepare merchant document
        merchant = {
            'name': data['name'],
            'email': data['email'],
            'phone': data.get('phone', ''),
            'address': data.get('address', ''),
            'merchant_code': merchant_code,
            'code_generated_at': datetime.utcnow(),
            'status': 'active',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        # Insert to database
        result = self.merchants.insert_one(merchant)
        merchant['_id'] = str(result.inserted_id)
        
        return merchant
    
    def update_merchant(self, merchant_id, data):
        """
        Update merchant
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            data (dict): Updated merchant data
            
        Returns:
            dict: Updated merchant document
            
        Raises:
            ValueError: If validation fails or merchant not found
        """
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        
        # Check if merchant exists
        merchant = self.merchants.find_one({'_id': merchant_id})
        if not merchant:
            raise ValueError('Merchant tidak ditemukan')
        
        # Check if email is being changed and already used by another merchant
        if 'email' in data and data['email'] != merchant['email']:
            existing = self.merchants.find_one({
                'email': data['email'],
                '_id': {'$ne': merchant_id}
            })
            if existing:
                raise ValueError('Email sudah digunakan oleh merchant lain')
        
        # Prepare update data
        update_data = {
            'updated_at': datetime.utcnow()
        }
        
        # Update allowed fields
        allowed_fields = ['name', 'email', 'phone', 'address', 'status']
        for field in allowed_fields:
            if field in data:
                update_data[field] = data[field]
        
        # Update in database
        self.merchants.update_one(
            {'_id': merchant_id},
            {'$set': update_data}
        )
        
        # Get updated merchant
        updated_merchant = self.merchants.find_one({'_id': merchant_id})
        updated_merchant['_id'] = str(updated_merchant['_id'])
        
        return updated_merchant
    
    def delete_merchant(self, merchant_id):
        """
        Delete merchant
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            
        Returns:
            bool: True if deleted successfully
            
        Raises:
            ValueError: If merchant not found or has associated users
        """
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        
        # Check if merchant exists
        merchant = self.merchants.find_one({'_id': merchant_id})
        if not merchant:
            raise ValueError('Merchant tidak ditemukan')
        
        # Check if merchant has users
        user_count = self.users.count_documents({'merchant_id': merchant_id})
        if user_count > 0:
            raise ValueError(
                f'Merchant tidak dapat dihapus karena masih memiliki {user_count} user. '
                'Hapus atau pindahkan user terlebih dahulu.'
            )
        
        # Delete merchant
        self.merchants.delete_one({'_id': merchant_id})
        
        return True
    
    def get_merchant_users(self, merchant_id):
        """
        Get all users for a merchant
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            
        Returns:
            list: List of user documents (without passwords)
        """
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        
        users = list(self.users.find(
            {'merchant_id': merchant_id},
            {'password': 0}  # Exclude password field
        ).sort('created_at', -1))
        
        # Convert ObjectId to string
        for user in users:
            user['_id'] = str(user['_id'])
            if user.get('merchant_id'):
                user['merchant_id'] = str(user['merchant_id'])
        
        return users
    
    def toggle_merchant_status(self, merchant_id):
        """
        Toggle merchant status between active and inactive
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            
        Returns:
            dict: Updated merchant document
            
        Raises:
            ValueError: If merchant not found
        """
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        
        # Get current merchant
        merchant = self.merchants.find_one({'_id': merchant_id})
        if not merchant:
            raise ValueError('Merchant tidak ditemukan')
        
        # Toggle status
        new_status = 'inactive' if merchant['status'] == 'active' else 'active'
        
        # Update in database
        self.merchants.update_one(
            {'_id': merchant_id},
            {
                '$set': {
                    'status': new_status,
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        # Get updated merchant
        updated_merchant = self.merchants.find_one({'_id': merchant_id})
        updated_merchant['_id'] = str(updated_merchant['_id'])
        
        return updated_merchant
    
    def get_merchant_statistics(self, merchant_id):
        """
        Get statistics for a merchant
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            
        Returns:
            dict: Statistics including user count, transaction count, etc.
        """
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        
        # Count users
        user_count = self.users.count_documents({'merchant_id': merchant_id})
        
        # Count transactions
        transaction_count = self.db.transactions.count_documents({'merchant_id': merchant_id})
        
        # Count chat messages
        chat_count = self.db.chat_history.count_documents({'merchant_id': merchant_id})
        
        return {
            'user_count': user_count,
            'transaction_count': transaction_count,
            'chat_count': chat_count
        }
    
    def regenerate_code(self, merchant_id):
        """
        Regenerate merchant code
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            
        Returns:
            dict: Updated merchant with new code
            
        Raises:
            ValueError: If merchant not found or regeneration fails
        """
        success, result = regenerate_merchant_code(merchant_id)
        
        if not success:
            raise ValueError(result)
        
        # Get updated merchant
        merchant = self.get_merchant_by_id(merchant_id)
        return merchant
    
    def get_pending_users(self, merchant_id):
        """
        Get all pending users for a merchant (waiting for activation)
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            
        Returns:
            list: List of pending user documents (without passwords)
        """
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        
        users = list(self.users.find(
            {
                'merchant_id': merchant_id,
                'is_active': False,
                'activation_status': 'pending'
            },
            {'password': 0}  # Exclude password field
        ).sort('requested_at', -1))
        
        # Convert ObjectId to string
        for user in users:
            user['_id'] = str(user['_id'])
            if user.get('merchant_id'):
                user['merchant_id'] = str(user['merchant_id'])
        
        return users
    
    def activate_user(self, merchant_id, user_id, activated_by_id):
        """
        Activate a pending user and send approval email
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            user_id (str or ObjectId): User ID to activate
            activated_by_id (str or ObjectId): ID of admin who activated
            
        Returns:
            dict: Activated user data
            
        Raises:
            ValueError: If user not found or not pending
        """
        from utils.email_sender import send_user_approved_email
        
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        if isinstance(activated_by_id, str):
            activated_by_id = ObjectId(activated_by_id)
        
        # Find user
        user = self.users.find_one({
            '_id': user_id,
            'merchant_id': merchant_id
        })
        
        if not user:
            raise ValueError('User tidak ditemukan')
        
        if user.get('is_active'):
            raise ValueError('User sudah aktif')
        
        # Get merchant info for email
        merchant = self.merchants.find_one({'_id': merchant_id})
        
        # Update user
        self.users.update_one(
            {'_id': user_id},
            {
                '$set': {
                    'is_active': True,
                    'activation_status': 'approved',
                    'role': 'accountant_merchant',
                    'activated_at': datetime.utcnow(),
                    'activated_by': activated_by_id,
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        # Get updated user
        updated_user = self.users.find_one({'_id': user_id}, {'password': 0})
        updated_user['_id'] = str(updated_user['_id'])
        if updated_user.get('merchant_id'):
            updated_user['merchant_id'] = str(updated_user['merchant_id'])
        if updated_user.get('activated_by'):
            updated_user['activated_by'] = str(updated_user['activated_by'])
        
        # Send approval email
        try:
            send_user_approved_email(
                email=user['email'],
                name=user['name'],
                merchant_name=merchant['name'],
                role='accountant_merchant'
            )
        except Exception as e:
            print(f"Warning: Failed to send approval email: {e}")
        
        return updated_user
    
    def reject_user(self, merchant_id, user_id):
        """
        Reject and delete a pending user, send rejection email
        
        Args:
            merchant_id (str or ObjectId): Merchant ID
            user_id (str or ObjectId): User ID to reject
            
        Returns:
            bool: True if deleted successfully
            
        Raises:
            ValueError: If user not found or already active
        """
        from utils.email_sender import send_user_rejected_email
        
        if isinstance(merchant_id, str):
            merchant_id = ObjectId(merchant_id)
        if isinstance(user_id, str):
            user_id = ObjectId(user_id)
        
        # Find user
        user = self.users.find_one({
            '_id': user_id,
            'merchant_id': merchant_id
        })
        
        if not user:
            raise ValueError('User tidak ditemukan')
        
        if user.get('is_active'):
            raise ValueError('User sudah aktif, tidak dapat dihapus')
        
        # Get merchant info for email
        merchant = self.merchants.find_one({'_id': merchant_id})
        
        # Send rejection email before deleting
        try:
            send_user_rejected_email(
                email=user['email'],
                name=user['name'],
                merchant_name=merchant['name'],
                reason=None
            )
        except Exception as e:
            print(f"Warning: Failed to send rejection email: {e}")
        
        # Delete user
        self.users.delete_one({'_id': user_id})
        
        return True

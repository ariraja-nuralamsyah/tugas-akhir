"""
OTP Model
Handles OTP (One-Time Password) storage and validation for 2FA
"""

from datetime import datetime, timedelta
from bson import ObjectId
from utils.db import get_db

class OTPModel:
    """OTP Model for two-factor authentication"""
    
    def __init__(self):
        self.db = get_db()
        self.collection = self.db.otp
    
    @classmethod
    def get_collection(cls):
        """Get OTP collection"""
        db = get_db()
        return db.otp
    
    @staticmethod
    def create_indexes():
        """Create indexes for OTP collection"""
        collection = OTPModel.get_collection()
        
        # TTL index - auto-delete expired OTPs
        collection.create_index(
            "expires_at",
            expireAfterSeconds=0
        )
        
        # Index for faster queries
        collection.create_index([
            ("user_id", 1),
            ("purpose", 1),
            ("is_used", 1)
        ])
        
        # Index for rate limiting check
        collection.create_index([
            ("user_id", 1),
            ("created_at", -1)
        ])
    
    @staticmethod
    def create(user_id, email, otp_code, purpose='password_change'):
        """
        Create new OTP record
        
        Args:
            user_id: User's ObjectId
            email: User's email
            otp_code: 6-digit OTP code
            purpose: Purpose of OTP (default: 'password_change')
            
        Returns:
            ObjectId: ID of created OTP record
        """
        collection = OTPModel.get_collection()
        otp_data = {
            'user_id': ObjectId(user_id),
            'email': email,
            'otp_code': otp_code,
            'purpose': purpose,
            'attempts': 0,
            'expires_at': datetime.utcnow() + timedelta(minutes=5),
            'is_used': False,
            'created_at': datetime.utcnow()
        }
        
        result = collection.insert_one(otp_data)
        return result.inserted_id
    
    @staticmethod
    def find_active(user_id, purpose='password_change'):
        """
        Find active (unused and not expired) OTP for user
        
        Args:
            user_id: User's ObjectId
            purpose: Purpose of OTP
            
        Returns:
            dict: OTP document or None
        """
        collection = OTPModel.get_collection()
        return collection.find_one({
            'user_id': ObjectId(user_id),
            'purpose': purpose,
            'is_used': False,
            'expires_at': {'$gt': datetime.utcnow()}
        })
    
    @staticmethod
    def count_recent(user_id, minutes=15):
        """
        Count OTP requests in last N minutes (for rate limiting)
        
        Args:
            user_id: User's ObjectId
            minutes: Time window in minutes
            
        Returns:
            int: Count of OTP requests
        """
        collection = OTPModel.get_collection()
        cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
        return collection.count_documents({
            'user_id': ObjectId(user_id),
            'created_at': {'$gte': cutoff_time}
        })
    
    @staticmethod
    def increment_attempts(otp_id):
        """
        Increment verification attempts counter
        
        Args:
            otp_id: OTP's ObjectId
            
        Returns:
            int: New attempts count
        """
        collection = OTPModel.get_collection()
        result = collection.find_one_and_update(
            {'_id': ObjectId(otp_id)},
            {'$inc': {'attempts': 1}},
            return_document=True
        )
        return result['attempts'] if result else 0
    
    @staticmethod
    def mark_as_used(otp_id):
        """
        Mark OTP as used
        
        Args:
            otp_id: OTP's ObjectId
        """
        collection = OTPModel.get_collection()
        collection.update_one(
            {'_id': ObjectId(otp_id)},
            {'$set': {'is_used': True}}
        )
    
    @staticmethod
    def invalidate_all(user_id, purpose='password_change'):
        """
        Invalidate all OTPs for user with specific purpose
        
        Args:
            user_id: User's ObjectId
            purpose: Purpose of OTP
            
        Returns:
            int: Number of OTPs invalidated
        """
        collection = OTPModel.get_collection()
        result = collection.update_many(
            {
                'user_id': ObjectId(user_id),
                'purpose': purpose,
                'is_used': False
            },
            {'$set': {'is_used': True}}
        )
        return result.modified_count
    
    @staticmethod
    def check_code(user_id, otp_code, purpose='password_change'):
        """
        Check OTP code validity WITHOUT marking as used
        Used for verification step before actual password change
        
        Args:
            user_id: User's ObjectId
            otp_code: 6-digit OTP code to check
            purpose: Purpose of OTP
            
        Returns:
            tuple: (success: bool, message: str, otp_doc: dict or None)
        """
        # Find active OTP
        otp = OTPModel.find_active(user_id, purpose)
        
        if not otp:
            return False, "Kode OTP tidak valid atau sudah kadaluarsa", None
        
        # Check attempts
        if otp['attempts'] >= 3:
            return False, "Terlalu banyak percobaan. Minta kode OTP baru.", None
        
        # Check code
        if otp['otp_code'] != otp_code:
            # Increment attempts (but don't mark as used)
            OTPModel.increment_attempts(otp['_id'])
            return False, "Kode OTP salah", None
        
        # Success - DO NOT mark as used yet
        return True, "Kode OTP valid", otp
    
    @staticmethod
    def verify_code(user_id, otp_code, purpose='password_change'):
        """
        Verify OTP code and mark as used
        Used for final password change step
        
        Args:
            user_id: User's ObjectId
            otp_code: 6-digit OTP code to verify
            purpose: Purpose of OTP
            
        Returns:
            tuple: (success: bool, message: str, otp_doc: dict or None)
        """
        # Find active OTP
        otp = OTPModel.find_active(user_id, purpose)
        
        if not otp:
            return False, "Kode OTP tidak valid atau sudah kadaluarsa", None
        
        # Check attempts
        if otp['attempts'] >= 3:
            return False, "Terlalu banyak percobaan. Minta kode OTP baru.", None
        
        # Verify code
        if otp['otp_code'] != otp_code:
            # Increment attempts
            OTPModel.increment_attempts(otp['_id'])
            return False, "Kode OTP salah", None
        
        # Success - mark as used
        OTPModel.mark_as_used(otp['_id'])
        return True, "Kode OTP valid", otp

# Initialize indexes when module is imported
try:
    OTPModel.create_indexes()
except Exception as e:
    print(f"Warning: Could not create OTP indexes: {e}")

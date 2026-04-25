"""
OTP Service
Business logic for OTP generation, verification, and management
"""

import random
import string
from models.otp_model import OTPModel

class OTPService:
    """Service for handling OTP operations"""
    
    @staticmethod
    def generate_otp(user_id, email, purpose='password_change'):
        """
        Generate new OTP for user
        
        Args:
            user_id: User's ID
            email: User's email
            purpose: Purpose of OTP (default: 'password_change')
            
        Returns:
            str: 6-digit OTP code
            
        Raises:
            Exception: If rate limit exceeded
        """
        # Check rate limiting (max 3 OTP requests per 15 minutes)
        recent_count = OTPModel.count_recent(user_id, minutes=15)
        if recent_count >= 3:
            raise Exception("Terlalu banyak permintaan OTP. Coba lagi dalam 15 menit.")
        
        # Invalidate all previous OTPs for this purpose
        OTPModel.invalidate_all(user_id, purpose)
        
        # Generate random 6-digit code
        otp_code = ''.join(random.choices(string.digits, k=6))
        
        # Create OTP record
        OTPModel.create(user_id, email, otp_code, purpose)
        
        return otp_code
    
    @staticmethod
    def check_otp(user_id, otp_code, purpose='password_change'):
        """
        Check OTP code validity WITHOUT marking as used
        Used for verification step before actual password change
        
        Args:
            user_id: User's ID
            otp_code: 6-digit OTP code to check
            purpose: Purpose of OTP
            
        Returns:
            tuple: (success: bool, message: str)
            
        Raises:
            Exception: If check fails
        """
        success, message, otp_doc = OTPModel.check_code(user_id, otp_code, purpose)
        
        if not success:
            raise Exception(message)
        
        return True, message
    
    @staticmethod
    def verify_otp(user_id, otp_code, purpose='password_change'):
        """
        Verify OTP code and mark as used
        Used for final password change step
        
        Args:
            user_id: User's ID
            otp_code: 6-digit OTP code to verify
            purpose: Purpose of OTP
            
        Returns:
            tuple: (success: bool, message: str)
            
        Raises:
            Exception: If verification fails
        """
        success, message, otp_doc = OTPModel.verify_code(user_id, otp_code, purpose)
        
        if not success:
            raise Exception(message)
        
        return True, message
    
    @staticmethod
    def invalidate_otp(user_id, purpose='password_change'):
        """
        Invalidate all OTPs for user
        
        Args:
            user_id: User's ID
            purpose: Purpose of OTP
            
        Returns:
            int: Number of OTPs invalidated
        """
        return OTPModel.invalidate_all(user_id, purpose)
    
    @staticmethod
    def check_rate_limit(user_id, minutes=15):
        """
        Check if user has exceeded rate limit
        
        Args:
            user_id: User's ID
            minutes: Time window in minutes
            
        Returns:
            tuple: (is_limited: bool, count: int, max_count: int)
        """
        count = OTPModel.count_recent(user_id, minutes)
        max_count = 3
        is_limited = count >= max_count
        
        return is_limited, count, max_count

# Create service instance
otp_service = OTPService()

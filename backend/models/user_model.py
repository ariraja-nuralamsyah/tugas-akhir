"""
User Model
Handles user data structure, validation, and database operations
"""

from datetime import datetime
from bson import ObjectId
import bcrypt
import re
from utils.db import get_db

class UserModel:
    """User model for authentication and user management"""
    
    def __init__(self):
        self.db = get_db()
        self.collection = self.db.users
        self._ensure_indexes()
    
    def _ensure_indexes(self):
        """Create necessary indexes for users collection"""
        try:
            # Create unique index on email
            self.collection.create_index("email", unique=True)
            print("✓ User indexes created successfully")
        except Exception as e:
            print(f"Note: User indexes may already exist - {e}")
    
    @staticmethod
    def validate_email(email):
        """
        Validate email format
        Returns: (is_valid, error_message)
        """
        if not email:
            return False, "Email tidak boleh kosong"
        
        # Basic email regex pattern
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Format email tidak valid"
        
        return True, None
    
    @staticmethod
    def validate_password(password):
        """
        Validate password requirements
        Returns: (is_valid, error_message)
        """
        if not password:
            return False, "Password tidak boleh kosong"
        
        if len(password) < 8:
            return False, "Password minimal 8 karakter"
        
        return True, None
    
    @staticmethod
    def validate_name(name):
        """
        Validate name
        Returns: (is_valid, error_message)
        """
        if not name or not name.strip():
            return False, "Nama tidak boleh kosong"
        
        if len(name.strip()) < 2:
            return False, "Nama minimal 2 karakter"
        
        return True, None
    
    @staticmethod
    def hash_password(password):
        """
        Hash password using bcrypt
        Returns: hashed password string
        """
        # Generate salt and hash password (12 rounds)
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed_password):
        """
        Verify password against hashed password
        Returns: True if password matches, False otherwise
        """
        try:
            return bcrypt.checkpw(
                password.encode('utf-8'),
                hashed_password.encode('utf-8')
            )
        except Exception:
            return False
    
    def create_user(self, email, password, name):
        """
        Create a new user
        Returns: (success, user_data or error_message)
        """
        # Validate email
        is_valid, error = self.validate_email(email)
        if not is_valid:
            return False, error
        
        # Validate password
        is_valid, error = self.validate_password(password)
        if not is_valid:
            return False, error
        
        # Validate name
        is_valid, error = self.validate_name(name)
        if not is_valid:
            return False, error
        
        # Check if email already exists
        if self.collection.find_one({"email": email.lower()}):
            return False, "Email sudah terdaftar"
        
        # Hash password
        hashed_password = self.hash_password(password)
        
        # Create user document
        user_doc = {
            "email": email.lower(),
            "password": hashed_password,
            "name": name.strip(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        try:
            # Insert user
            result = self.collection.insert_one(user_doc)
            
            # Return user data without password
            user_data = {
                "id": str(result.inserted_id),
                "email": user_doc["email"],
                "name": user_doc["name"],
                "created_at": user_doc["created_at"].isoformat()
            }
            
            return True, user_data
        
        except Exception as e:
            return False, f"Gagal membuat user: {str(e)}"
    
    def find_by_email(self, email):
        """
        Find user by email
        Returns: user document or None
        """
        try:
            return self.collection.find_one({"email": email.lower()})
        except Exception:
            return None
    
    def find_by_id(self, user_id):
        """
        Find user by ID
        Returns: user document or None
        """
        try:
            return self.collection.find_one({"_id": ObjectId(user_id)})
        except Exception:
            return None
    
    def get_user_data(self, user_doc):
        """
        Convert user document to safe user data (without password)
        Returns: user data dictionary
        """
        if not user_doc:
            return None
        
        user_data = {
            "id": str(user_doc["_id"]),
            "email": user_doc["email"],
            "name": user_doc["name"],
            "created_at": user_doc["created_at"].isoformat()
        }
        
        # Include role if exists
        if "role" in user_doc:
            user_data["role"] = user_doc["role"]
        
        # Include merchant_id if exists
        if "merchant_id" in user_doc and user_doc["merchant_id"]:
            user_data["merchant_id"] = str(user_doc["merchant_id"])
        
        # Include permissions if exists
        if "permissions" in user_doc:
            user_data["permissions"] = user_doc["permissions"]
        
        return user_data
    
    def update_user(self, user_id, update_data):
        """
        Update user data
        Returns: (success, message)
        """
        try:
            # Add updated_at timestamp
            update_data["updated_at"] = datetime.utcnow()
            
            # Update user
            result = self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
            
            if result.modified_count > 0:
                return True, "User berhasil diupdate"
            else:
                return False, "User tidak ditemukan atau tidak ada perubahan"
        
        except Exception as e:
            return False, f"Gagal update user: {str(e)}"
    
    def delete_user(self, user_id):
        """
        Delete user
        Returns: (success, message)
        """
        try:
            result = self.collection.delete_one({"_id": ObjectId(user_id)})
            
            if result.deleted_count > 0:
                return True, "User berhasil dihapus"
            else:
                return False, "User tidak ditemukan"
        
        except Exception as e:
            return False, f"Gagal menghapus user: {str(e)}"

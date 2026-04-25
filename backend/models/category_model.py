"""
Category Model
Handles category data structure, validation, and database operations for multi-tenant system
"""

from datetime import datetime
from bson import ObjectId
from utils.db import get_db

class CategoryModel:
    """Category model for multi-tenant category management"""
    
    CATEGORY_TYPES = ['income', 'expense']
    
    def __init__(self):
        self.db = get_db()
        self.collection = self.db.categories
        self._ensure_indexes()
    
    def _ensure_indexes(self):
        """Create necessary indexes for categories collection"""
        try:
            # Create indexes for better query performance
            self.collection.create_index([("merchant_id", 1), ("type", 1)])
            self.collection.create_index([("merchant_id", 1), ("name", 1), ("type", 1)])
            self.collection.create_index([("is_default", 1), ("is_active", 1)])
            self.collection.create_index([("merchant_id", 1), ("is_active", 1)])
            print("✓ Category indexes created successfully")
        except Exception as e:
            print(f"Note: Category indexes may already exist - {e}")
    
    @staticmethod
    def validate_name(name):
        """
        Validate category name
        Returns: (is_valid, error_message)
        """
        if not name:
            return False, "Nama kategori tidak boleh kosong"
        
        if len(name.strip()) < 2:
            return False, "Nama kategori minimal 2 karakter"
        
        if len(name) > 50:
            return False, "Nama kategori maksimal 50 karakter"
        
        return True, None
    
    @staticmethod
    def validate_type(category_type):
        """
        Validate category type
        Returns: (is_valid, error_message)
        """
        if not category_type:
            return False, "Tipe kategori tidak boleh kosong"
        
        if category_type not in CategoryModel.CATEGORY_TYPES:
            return False, f"Tipe kategori harus 'income' atau 'expense'"
        
        return True, None
    
    def check_duplicate(self, merchant_id, name, category_type, exclude_id=None):
        """
        Check if category name already exists for merchant + type
        Returns: (is_duplicate, error_message)
        """
        query = {
            "name": name.strip(),
            "type": category_type
        }
        
        # Check for default categories or merchant-specific categories
        if merchant_id:
            query["$or"] = [
                {"is_default": True},
                {"merchant_id": ObjectId(merchant_id)}
            ]
        else:
            query["is_default"] = True
        
        # Exclude current category when updating
        if exclude_id:
            query["_id"] = {"$ne": ObjectId(exclude_id)}
        
        existing = self.collection.find_one(query)
        
        if existing:
            return True, f"Kategori '{name}' sudah ada untuk tipe {category_type}"
        
        return False, None
    
    def create_category(self, merchant_id, user_id, user_name, name, category_type, is_default=False):
        """
        Create a new category
        Returns: (success, category_data or error_message)
        """
        # Validate name
        is_valid, error = self.validate_name(name)
        if not is_valid:
            return False, error
        
        # Validate type
        is_valid, error = self.validate_type(category_type)
        if not is_valid:
            return False, error
        
        # Check duplicate
        is_duplicate, error = self.check_duplicate(merchant_id, name, category_type)
        if is_duplicate:
            return False, error
        
        # Create category document
        category_doc = {
            "merchant_id": ObjectId(merchant_id) if merchant_id else None,
            "name": name.strip(),
            "type": category_type,
            "is_default": is_default,
            "is_active": True,
            "created_by": ObjectId(user_id) if user_id else None,
            "created_by_name": user_name if user_name else "System",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        try:
            result = self.collection.insert_one(category_doc)
            
            # Return category data
            category_data = {
                "id": str(result.inserted_id),
                "merchant_id": str(category_doc["merchant_id"]) if category_doc["merchant_id"] else None,
                "name": category_doc["name"],
                "type": category_doc["type"],
                "is_default": category_doc["is_default"],
                "is_active": category_doc["is_active"],
                "created_by": str(category_doc["created_by"]) if category_doc["created_by"] else None,
                "created_by_name": category_doc["created_by_name"],
                "created_at": category_doc["created_at"].isoformat()
            }
            
            return True, category_data
        
        except Exception as e:
            return False, f"Gagal membuat kategori: {str(e)}"
    
    def get_categories(self, merchant_id=None, category_type=None, include_inactive=False):
        """
        Get categories (default + merchant-specific)
        Returns: list of categories
        """
        try:
            query = {}
            
            # Filter by merchant: get default categories + merchant's custom categories
            if merchant_id:
                query["$or"] = [
                    {"is_default": True},
                    {"merchant_id": ObjectId(merchant_id)}
                ]
            else:
                # For super admin, get only default categories
                query["is_default"] = True
            
            # Filter by type
            if category_type:
                query["type"] = category_type
            
            # Filter by active status
            if not include_inactive:
                query["is_active"] = True
            
            categories = list(self.collection.find(query).sort("name", 1))
            
            # Convert to list of dicts
            result = []
            for cat in categories:
                cat_dict = {
                    "id": str(cat["_id"]),
                    "merchant_id": str(cat["merchant_id"]) if cat.get("merchant_id") else None,
                    "name": cat["name"],
                    "type": cat["type"],
                    "is_default": cat["is_default"],
                    "is_active": cat["is_active"],
                    "created_by": str(cat["created_by"]) if cat.get("created_by") else None,
                    "created_by_name": cat.get("created_by_name", ""),
                    "created_at": cat["created_at"].isoformat(),
                    "updated_at": cat["updated_at"].isoformat()
                }
                result.append(cat_dict)
            
            return result
        
        except Exception as e:
            print(f"Error getting categories: {e}")
            return []
    
    def get_category_by_id(self, category_id):
        """
        Get a single category by ID
        Returns: category dict or None
        """
        try:
            category = self.collection.find_one({"_id": ObjectId(category_id)})
            
            if not category:
                return None
            
            cat_dict = {
                "id": str(category["_id"]),
                "merchant_id": str(category["merchant_id"]) if category.get("merchant_id") else None,
                "name": category["name"],
                "type": category["type"],
                "is_default": category["is_default"],
                "is_active": category["is_active"],
                "created_by": str(category["created_by"]) if category.get("created_by") else None,
                "created_by_name": category.get("created_by_name", ""),
                "created_at": category["created_at"].isoformat(),
                "updated_at": category["updated_at"].isoformat()
            }
            
            return cat_dict
        
        except Exception:
            return None
    
    def update_category(self, category_id, name=None):
        """
        Update category name
        Returns: (success, message)
        """
        try:
            category = self.collection.find_one({"_id": ObjectId(category_id)})
            
            if not category:
                return False, "Kategori tidak ditemukan"
            
            update_fields = {}
            
            # Update name if provided
            if name:
                is_valid, error = self.validate_name(name)
                if not is_valid:
                    return False, error
                
                # Check duplicate (exclude current category)
                merchant_id = str(category["merchant_id"]) if category.get("merchant_id") else None
                is_duplicate, error = self.check_duplicate(
                    merchant_id, 
                    name, 
                    category["type"], 
                    exclude_id=category_id
                )
                if is_duplicate:
                    return False, error
                
                update_fields["name"] = name.strip()
            
            if not update_fields:
                return False, "Tidak ada data yang diupdate"
            
            update_fields["updated_at"] = datetime.utcnow()
            
            result = self.collection.update_one(
                {"_id": ObjectId(category_id)},
                {"$set": update_fields}
            )
            
            if result.modified_count > 0:
                return True, "Kategori berhasil diupdate"
            else:
                return False, "Tidak ada perubahan pada kategori"
        
        except Exception as e:
            return False, f"Gagal update kategori: {str(e)}"
    
    def toggle_active(self, category_id, is_active):
        """
        Toggle category active status
        Returns: (success, message)
        """
        try:
            result = self.collection.update_one(
                {"_id": ObjectId(category_id)},
                {"$set": {"is_active": is_active, "updated_at": datetime.utcnow()}}
            )
            
            if result.modified_count > 0:
                status = "diaktifkan" if is_active else "dinonaktifkan"
                return True, f"Kategori berhasil {status}"
            else:
                return False, "Kategori tidak ditemukan"
        
        except Exception as e:
            return False, f"Gagal mengubah status kategori: {str(e)}"
    
    def delete_category(self, category_id):
        """
        Delete a category
        Returns: (success, message)
        """
        try:
            result = self.collection.delete_one({"_id": ObjectId(category_id)})
            
            if result.deleted_count > 0:
                return True, "Kategori berhasil dihapus"
            else:
                return False, "Kategori tidak ditemukan"
        
        except Exception as e:
            return False, f"Gagal menghapus kategori: {str(e)}"
    
    def check_category_usage(self, category_name, merchant_id):
        """
        Check if category is being used in transactions for a specific merchant
        Returns: (is_used, transaction_count)
        """
        try:
            query = {
                "category": category_name,
                "merchant_id": ObjectId(merchant_id)
            }
            
            count = self.db.transactions.count_documents(query)
            return count > 0, count
        
        except Exception as e:
            print(f"Error checking category usage: {e}")
            return False, 0
    
    def check_category_usage_all_merchants(self, category_name):
        """
        Check if default category is being used across ALL merchants
        Returns: (is_used, transaction_count)
        """
        try:
            query = {"category": category_name}
            
            count = self.db.transactions.count_documents(query)
            return count > 0, count
        
        except Exception as e:
            print(f"Error checking category usage across all merchants: {e}")
            return False, 0
    
    def get_category_by_name(self, name, merchant_id):
        """
        Get category by name for a specific merchant
        Returns: category dict or None
        """
        try:
            query = {
                "name": name,
                "$or": [
                    {"is_default": True},
                    {"merchant_id": ObjectId(merchant_id)}
                ]
            }
            
            category = self.collection.find_one(query)
            
            if not category:
                return None
            
            cat_dict = {
                "_id": category["_id"],
                "id": str(category["_id"]),
                "merchant_id": str(category["merchant_id"]) if category.get("merchant_id") else None,
                "name": category["name"],
                "type": category["type"],
                "is_default": category["is_default"],
                "is_active": category["is_active"],
                "created_by": str(category["created_by"]) if category.get("created_by") else None,
                "created_by_name": category.get("created_by_name", ""),
                "created_at": category["created_at"].isoformat(),
                "updated_at": category["updated_at"].isoformat()
            }
            
            return cat_dict
        
        except Exception as e:
            print(f"Error getting category by name: {e}")
            return None
    
    def sync_category_name_to_transactions(self, category_id, new_name):
        """
        Sync category name to all transactions when category name is updated
        This maintains denormalization consistency
        Returns: (success, updated_count or error_message)
        """
        try:
            # Update all transactions with this category_id
            result = self.db.transactions.update_many(
                {"category_id": ObjectId(category_id)},
                {
                    "$set": {
                        "category_name": new_name,
                        "category": new_name,  # Backward compatibility
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            return True, result.modified_count
        
        except Exception as e:
            print(f"Error syncing category name to transactions: {e}")
            return False, f"Gagal sync nama kategori ke transaksi: {str(e)}"

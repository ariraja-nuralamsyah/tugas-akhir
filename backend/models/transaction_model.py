"""
Transaction Model
Handles transaction data structure, validation, and database operations
"""

from datetime import datetime
from bson import ObjectId
from utils.db import get_db

class TransactionModel:
    """Transaction model for financial transaction management"""
    
    TRANSACTION_TYPES = ['income', 'expense']
    
    def __init__(self):
        self.db = get_db()
        self.collection = self.db.transactions
        self._ensure_indexes()
    
    def _ensure_indexes(self):
        """Create necessary indexes for transactions collection"""
        try:
            # Create indexes for better query performance with merchant_id
            self.collection.create_index("user_id")
            self.collection.create_index("merchant_id")
            self.collection.create_index([("merchant_id", 1), ("date", -1)])
            self.collection.create_index([("merchant_id", 1), ("type", 1)])
            self.collection.create_index([("merchant_id", 1), ("category", 1)])
            self.collection.create_index([("merchant_id", 1), ("user_id", 1), ("date", -1)])
            print("✓ Transaction indexes created successfully")
        except Exception as e:
            print(f"Note: Transaction indexes may already exist - {e}")
    
    @staticmethod
    def validate_type(transaction_type):
        """
        Validate transaction type
        Returns: (is_valid, error_message)
        """
        if not transaction_type:
            return False, "Tipe transaksi tidak boleh kosong"
        
        if transaction_type not in TransactionModel.TRANSACTION_TYPES:
            return False, f"Tipe transaksi harus 'income' atau 'expense'"
        
        return True, None
    
    @staticmethod
    def validate_amount(amount):
        """
        Validate transaction amount
        Returns: (is_valid, error_message)
        """
        if amount is None:
            return False, "Jumlah tidak boleh kosong"
        
        try:
            amount_float = float(amount)
            if amount_float <= 0:
                return False, "Jumlah harus lebih besar dari 0"
            return True, None
        except (ValueError, TypeError):
            return False, "Jumlah harus berupa angka"
    
    def validate_category(self, category_id, transaction_type, merchant_id):
        """
        Validate transaction category by ID and check if exists and active in database
        Returns: (is_valid, error_message, category_data)
        """
        if not category_id:
            return False, "Kategori tidak boleh kosong", None
        
        try:
            # Get category from database
            category = self.db.categories.find_one({"_id": ObjectId(category_id)})
            
            if not category:
                return False, "Kategori tidak ditemukan", None
            
            # Check if category is active
            if not category.get('is_active', False):
                return False, "Kategori tidak aktif", None
            
            # Check if category type matches transaction type
            if category.get('type') != transaction_type:
                return False, f"Kategori tidak sesuai dengan tipe transaksi", None
            
            # Check if category belongs to merchant (default or merchant-specific)
            if not category.get('is_default', False):
                if str(category.get('merchant_id')) != str(merchant_id):
                    return False, "Kategori tidak tersedia untuk merchant ini", None
            
            # Return category data for denormalization
            category_data = {
                "id": str(category['_id']),
                "name": category['name'],
                "type": category['type']
            }
            
            return True, None, category_data
            
        except Exception as e:
            return False, f"Gagal validasi kategori: {str(e)}", None
    
    @staticmethod
    def validate_date(date_value):
        """
        Validate transaction date
        Returns: (is_valid, error_message, parsed_date)
        """
        if not date_value:
            return False, "Tanggal tidak boleh kosong", None
        
        # If already datetime object
        if isinstance(date_value, datetime):
            return True, None, date_value
        
        # Try to parse string date
        try:
            # Support ISO format
            if isinstance(date_value, str):
                parsed_date = datetime.fromisoformat(date_value.replace('Z', '+00:00'))
                return True, None, parsed_date
        except (ValueError, AttributeError):
            return False, "Format tanggal tidak valid. Gunakan format ISO (YYYY-MM-DDTHH:MM:SS)", None
        
        return False, "Format tanggal tidak valid", None
    
    @staticmethod
    def validate_description(description):
        """
        Validate transaction description (optional)
        Returns: (is_valid, error_message)
        """
        if description and len(description) > 500:
            return False, "Deskripsi maksimal 500 karakter"
        
        return True, None
    
    def create_transaction(self, user_id, merchant_id, user_name, transaction_type, amount, category_id, date, description=""):
        """
        Create a new transaction with merchant_id and audit trail
        Uses category_id with denormalization (stores both ID and name)
        Returns: (success, transaction_data or error_message)
        """
        # Validate type
        is_valid, error = self.validate_type(transaction_type)
        if not is_valid:
            return False, error
        
        # Validate amount
        is_valid, error = self.validate_amount(amount)
        if not is_valid:
            return False, error
        
        # Validate category (check database for active categories)
        is_valid, error, category_data = self.validate_category(category_id, transaction_type, merchant_id)
        if not is_valid:
            return False, error
        
        # Validate date
        is_valid, error, parsed_date = self.validate_date(date)
        if not is_valid:
            return False, error
        
        # Validate description
        is_valid, error = self.validate_description(description)
        if not is_valid:
            return False, error
        
        # Create transaction document with merchant_id and audit trail
        # Denormalization: store both category_id (reference) and category_name (for performance)
        transaction_doc = {
            "merchant_id": ObjectId(merchant_id),
            "user_id": ObjectId(user_id),
            "type": transaction_type,
            "amount": float(amount),
            "category_id": ObjectId(category_id),
            "category_name": category_data['name'],  # Denormalized for performance
            "category": category_data['name'],  # Backward compatibility
            "date": parsed_date,
            "description": description.strip() if description else "",
            "created_by": ObjectId(user_id),
            "created_by_name": user_name,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        try:
            # Insert transaction
            result = self.collection.insert_one(transaction_doc)
            
            # Return transaction data
            transaction_data = {
                "id": str(result.inserted_id),
                "merchant_id": str(transaction_doc["merchant_id"]),
                "user_id": str(transaction_doc["user_id"]),
                "type": transaction_doc["type"],
                "amount": transaction_doc["amount"],
                "category_id": str(transaction_doc["category_id"]),
                "category_name": transaction_doc["category_name"],
                "category": transaction_doc["category"],  # Backward compatibility
                "date": transaction_doc["date"].isoformat(),
                "description": transaction_doc["description"],
                "created_by": str(transaction_doc["created_by"]),
                "created_by_name": transaction_doc["created_by_name"],
                "created_at": transaction_doc["created_at"].isoformat()
            }
            
            return True, transaction_data
        
        except Exception as e:
            return False, f"Gagal membuat transaksi: {str(e)}"
    
    def get_transactions(self, merchant_id, filters=None):
        """
        Get all transactions for a merchant with optional filters
        Returns: list of transactions
        """
        try:
            # Filter by merchant_id for data isolation
            query = {"merchant_id": ObjectId(merchant_id)}
            
            # Apply filters if provided
            if filters:
                # Filter by type
                if filters.get('type'):
                    query['type'] = filters['type']
                
                # Filter by category
                if filters.get('category'):
                    query['category'] = filters['category']
                
                # Filter by date range
                if filters.get('start_date') or filters.get('end_date'):
                    date_query = {}
                    
                    if filters.get('start_date'):
                        is_valid, error, start_date = self.validate_date(filters['start_date'])
                        if is_valid:
                            # Set to start of day (00:00:00)
                            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
                            date_query['$gte'] = start_date
                    
                    if filters.get('end_date'):
                        is_valid, error, end_date = self.validate_date(filters['end_date'])
                        if is_valid:
                            # Set to end of day (23:59:59.999999)
                            end_date = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)
                            date_query['$lte'] = end_date
                    
                    if date_query:
                        query['date'] = date_query
            
            # Get transactions sorted by date (newest first)
            # transactions = list(self.collection.find(query).sort("date", -1))
            transactions = list(self.collection.find(query).sort("created_at", -1))
            
            # Convert to list of dicts with audit info
            result = []
            for trans in transactions:
                trans_dict = {
                    "id": str(trans["_id"]),
                    "_id": str(trans["_id"]),  # For compatibility
                    "merchant_id": str(trans["merchant_id"]),
                    "user_id": str(trans["user_id"]),
                    "type": trans["type"],
                    "amount": trans["amount"],
                    "category_id": str(trans["category_id"]) if trans.get("category_id") else None,
                    "category_name": trans.get("category_name", trans.get("category", "")),
                    "category": trans.get("category_name", trans.get("category", "")),  # Backward compatibility
                    "date": trans["date"].isoformat(),
                    "description": trans.get("description", ""),
                    "created_at": trans["created_at"].isoformat()
                }
                
                # Always check transaction_details (source of truth)
                detail_count = self.db.transaction_details.count_documents({
                    "transaction_id": trans["_id"]
                })
                
                trans_dict["has_details"] = detail_count > 0
                trans_dict["detail_count"] = detail_count
                
                # Add audit trail info if available
                if trans.get("created_by"):
                    trans_dict["created_by"] = str(trans["created_by"])
                    trans_dict["created_by_name"] = trans.get("created_by_name", "")
                
                if trans.get("updated_by"):
                    trans_dict["updated_by"] = str(trans["updated_by"])
                    trans_dict["updated_by_name"] = trans.get("updated_by_name", "")
                    trans_dict["updated_at"] = trans["updated_at"].isoformat()
                
                result.append(trans_dict)
            
            return result
        
        except Exception as e:
            print(f"Error getting transactions: {e}")
            return []
    
    def get_transaction_by_id(self, merchant_id, transaction_id):
        """
        Get a single transaction by ID with merchant_id filter
        Returns: transaction dict or None
        """
        try:
            transaction = self.collection.find_one({
                "_id": ObjectId(transaction_id),
                "merchant_id": ObjectId(merchant_id)
            })
            
            if not transaction:
                return None
            
            trans_dict = {
                "id": str(transaction["_id"]),
                "merchant_id": str(transaction["merchant_id"]),
                "user_id": str(transaction["user_id"]),
                "type": transaction["type"],
                "amount": transaction["amount"],
                "category_id": str(transaction["category_id"]) if transaction.get("category_id") else None,
                "category_name": transaction.get("category_name", transaction.get("category", "")),
                "category": transaction.get("category_name", transaction.get("category", "")),  # Backward compatibility
                "date": transaction["date"].isoformat(),
                "description": transaction.get("description", ""),
                "created_at": transaction["created_at"].isoformat()
            }
            
            # Add audit trail info if available
            if transaction.get("created_by"):
                trans_dict["created_by"] = str(transaction["created_by"])
                trans_dict["created_by_name"] = transaction.get("created_by_name", "")
            
            if transaction.get("updated_by"):
                trans_dict["updated_by"] = str(transaction["updated_by"])
                trans_dict["updated_by_name"] = transaction.get("updated_by_name", "")
                trans_dict["updated_at"] = transaction["updated_at"].isoformat()
            
            return trans_dict
        
        except Exception:
            return None
    
    def update_transaction(self, merchant_id, user_id, user_name, transaction_id, update_data):
        """
        Update a transaction with merchant_id filter and audit trail
        Returns: (success, message)
        """
        try:
            # Validate transaction exists and belongs to merchant
            existing = self.collection.find_one({
                "_id": ObjectId(transaction_id),
                "merchant_id": ObjectId(merchant_id)
            })
            
            if not existing:
                return False, "Transaksi tidak ditemukan"
            
            # Prepare update data
            update_fields = {}
            
            # Validate and update type
            if 'type' in update_data:
                is_valid, error = self.validate_type(update_data['type'])
                if not is_valid:
                    return False, error
                update_fields['type'] = update_data['type']
            
            # Validate and update amount
            if 'amount' in update_data:
                is_valid, error = self.validate_amount(update_data['amount'])
                if not is_valid:
                    return False, error
                update_fields['amount'] = float(update_data['amount'])
            
            # Validate and update category (check database)
            if 'category_id' in update_data:
                transaction_type = update_fields.get('type', existing['type'])
                is_valid, error, category_data = self.validate_category(update_data['category_id'], transaction_type, merchant_id)
                if not is_valid:
                    return False, error
                # Update both ID and name (denormalization)
                update_fields['category_id'] = ObjectId(update_data['category_id'])
                update_fields['category_name'] = category_data['name']
                update_fields['category'] = category_data['name']  # Backward compatibility
            
            # Validate and update date
            if 'date' in update_data:
                is_valid, error, parsed_date = self.validate_date(update_data['date'])
                if not is_valid:
                    return False, error
                update_fields['date'] = parsed_date
            
            # Validate and update description
            if 'description' in update_data:
                is_valid, error = self.validate_description(update_data['description'])
                if not is_valid:
                    return False, error
                update_fields['description'] = update_data['description'].strip()
            
            if not update_fields:
                return False, "Tidak ada data yang diupdate"
            
            # Add audit trail for update
            update_fields['updated_by'] = ObjectId(user_id)
            update_fields['updated_by_name'] = user_name
            update_fields['updated_at'] = datetime.utcnow()
            
            # Update transaction
            result = self.collection.update_one(
                {"_id": ObjectId(transaction_id), "merchant_id": ObjectId(merchant_id)},
                {"$set": update_fields}
            )
            
            if result.modified_count > 0:
                return True, "Transaksi berhasil diupdate"
            else:
                return False, "Tidak ada perubahan pada transaksi"
        
        except Exception as e:
            return False, f"Gagal update transaksi: {str(e)}"
    
    def delete_transaction(self, merchant_id, transaction_id):
        """
        Delete a transaction with merchant_id filter
        Returns: (success, message)
        """
        try:
            result = self.collection.delete_one({
                "_id": ObjectId(transaction_id),
                "merchant_id": ObjectId(merchant_id)
            })
            
            if result.deleted_count > 0:
                return True, "Transaksi berhasil dihapus"
            else:
                return False, "Transaksi tidak ditemukan"
        
        except Exception as e:
            return False, f"Gagal menghapus transaksi: {str(e)}"

"""
Transaction Detail Model
Handles transaction details for POS sales
"""

from datetime import datetime
from bson import ObjectId
from utils.db import get_db

class TransactionDetailModel:
    """Model for managing transaction details"""
    
    @staticmethod
    def create_details(details_data):
        """
        Create transaction details (bulk insert)
        
        Args:
            details_data (list): List of detail documents
            
        Returns:
            list: Inserted detail IDs
        """
        db = get_db()
        
        # Prepare detail documents
        details = []
        for detail in details_data:
            details.append({
                'transaction_id': ObjectId(detail['transaction_id']),
                'product_id': ObjectId(detail['product_id']),
                'product_name': detail['product_name'],
                'product_price': float(detail['product_price']),
                'quantity': int(detail['quantity']),
                'subtotal': float(detail['subtotal']),
                'created_at': datetime.utcnow()
            })
        
        # Bulk insert
        result = db.transaction_details.insert_many(details)
        
        return [str(id) for id in result.inserted_ids]
    
    @staticmethod
    def get_details_by_transaction(transaction_id):
        """
        Get all details for a transaction
        
        Args:
            transaction_id (str): Transaction ID
            
        Returns:
            list: List of transaction details
        """
        db = get_db()
        
        details = list(db.transaction_details.find({
            'transaction_id': ObjectId(transaction_id)
        }).sort('created_at', 1))
        
        return details
    
    @staticmethod
    def delete_by_transaction(transaction_id):
        """
        Delete all details for a transaction
        
        Args:
            transaction_id (str): Transaction ID
            
        Returns:
            int: Number of deleted details
        """
        db = get_db()
        
        result = db.transaction_details.delete_many({
            'transaction_id': ObjectId(transaction_id)
        })
        
        return result.deleted_count
    
    @staticmethod
    def create_indexes():
        """Create indexes for transaction_details collection"""
        db = get_db()
        
        # Index for transaction_id (for querying details by transaction)
        db.transaction_details.create_index([('transaction_id', 1)])
        
        # Index for product_id (for checking product usage)
        db.transaction_details.create_index([('product_id', 1)])
        
        # Index for transaction_id + created_at (for sorting)
        db.transaction_details.create_index([('transaction_id', 1), ('created_at', 1)])
        
        print("Transaction detail indexes created successfully")

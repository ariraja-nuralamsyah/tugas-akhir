"""
Import Service
Handles bulk transaction import from Excel files
"""

from datetime import datetime
from bson import ObjectId
from utils.db import get_db


class ImportService:
    def __init__(self):
        self.db = get_db()
    
    def import_transactions(self, merchant_id, user_id, user_name, transactions_data):
        """
        Bulk import transactions
        
        Args:
            merchant_id: Merchant ID
            user_id: User ID who is importing
            user_name: User name for audit trail
            transactions_data: List of validated transaction dictionaries
            
        Returns:
            dict: Import result with success/error counts and details
        """
        success_count = 0
        failed_count = 0
        errors = []
        imported_ids = []
        
        try:
            for transaction in transactions_data:
                try:
                    # Prepare transaction document
                    transaction_doc = {
                        'merchant_id': ObjectId(merchant_id),
                        'user_id': ObjectId(user_id),
                        'type': transaction['type'],
                        'amount': transaction['amount'],
                        'category': transaction['category'],
                        'date': transaction['date'],
                        'description': transaction['description'],
                        'created_by': ObjectId(user_id),
                        'created_by_name': user_name,
                        'created_at': datetime.utcnow(),
                        'updated_at': datetime.utcnow(),
                        'updated_by': None,
                        'updated_by_name': None
                    }
                    
                    # Insert transaction
                    result = self.db.transactions.insert_one(transaction_doc)
                    imported_ids.append(str(result.inserted_id))
                    success_count += 1
                    
                except Exception as e:
                    failed_count += 1
                    row_num = transaction.get('row_number', 'Unknown')
                    errors.append(f"Baris {row_num}: Gagal menyimpan - {str(e)}")
            
            return {
                'success': True,
                'summary': {
                    'total_rows': len(transactions_data),
                    'success_count': success_count,
                    'failed_count': failed_count,
                    'success_rate': round((success_count / len(transactions_data) * 100) if len(transactions_data) > 0 else 0, 2)
                },
                'imported_ids': imported_ids,
                'errors': errors
            }
            
        except Exception as e:
            return {
                'success': False,
                'summary': {
                    'total_rows': len(transactions_data),
                    'success_count': success_count,
                    'failed_count': failed_count,
                    'success_rate': 0
                },
                'imported_ids': imported_ids,
                'errors': [f"Import gagal: {str(e)}"] + errors
            }
    
    def validate_import_permission(self, user_role):
        """
        Validate if user has permission to import transactions
        
        Args:
            user_role: User's role
            
        Returns:
            bool: True if user can import, False otherwise
        """
        # Both admin_merchant and accountant_merchant can import
        allowed_roles = ['admin_merchant', 'accountant_merchant']
        return user_role in allowed_roles
    
    def get_import_statistics(self, merchant_id, start_date=None, end_date=None):
        """
        Get import statistics for a merchant
        
        Args:
            merchant_id: Merchant ID
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            dict: Import statistics
        """
        try:
            query = {'merchant_id': ObjectId(merchant_id)}
            
            if start_date:
                query['created_at'] = {'$gte': start_date}
            if end_date:
                if 'created_at' in query:
                    query['created_at']['$lte'] = end_date
                else:
                    query['created_at'] = {'$lte': end_date}
            
            total_transactions = self.db.transactions.count_documents(query)
            
            # Get transactions grouped by created_by
            pipeline = [
                {'$match': query},
                {'$group': {
                    '_id': '$created_by_name',
                    'count': {'$sum': 1}
                }},
                {'$sort': {'count': -1}}
            ]
            
            imports_by_user = list(self.db.transactions.aggregate(pipeline))
            
            return {
                'total_transactions': total_transactions,
                'imports_by_user': imports_by_user
            }
            
        except Exception as e:
            return {
                'total_transactions': 0,
                'imports_by_user': [],
                'error': str(e)
            }

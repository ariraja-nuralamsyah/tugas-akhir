"""
Finance Service
Handles financial transaction business logic and calculations
"""

from datetime import datetime, timedelta
from collections import defaultdict
from models.transaction_model import TransactionModel
from services.category_service import CategoryService
from utils.rbac import check_permission

class FinanceService:
    """Service for handling financial operations"""
    
    def __init__(self):
        self.transaction_model = TransactionModel()
        self.category_service = CategoryService()
    
    def create_transaction(self, user, data):
        """
        Create a new transaction with merchant context
        
        Args:
            user: User dict from JWT token (contains _id, merchant_id, name, role)
            data: Transaction data dict (category_id or category name for backward compatibility)
        
        Returns:
            (success, transaction_data or error_message)
        """
        # Check permission
        if not check_permission(user, 'transaction:create'):
            return False, "Anda tidak memiliki izin untuk membuat transaksi"
        
        # Extract data
        transaction_type = data.get('type', '').lower()
        amount = data.get('amount')
        date = data.get('date')
        description = data.get('description', '')
        
        # Handle backward compatibility: accept both category_id and category (name)
        category_id = data.get('category_id')
        
        if not category_id:
            # Backward compatibility: convert category name to category_id
            category_name = data.get('category', '')
            if not category_name:
                return False, "Kategori tidak boleh kosong"
            
            # Find category by name and type
            success, categories = self.category_service.get_categories(user, category_type=transaction_type, include_inactive=False)
            if not success:
                return False, f"Gagal mengambil kategori: {categories}"
            
            # Find matching category
            matching_category = None
            for cat in categories:
                if cat['name'] == category_name:
                    matching_category = cat
                    break
            
            if not matching_category:
                return False, f"Kategori '{category_name}' tidak ditemukan atau tidak aktif"
            
            category_id = matching_category['id']
        
        # Create transaction using model with merchant_id and audit trail
        return self.transaction_model.create_transaction(
            user['_id'], 
            user['merchant_id'], 
            user['name'],
            transaction_type, 
            amount, 
            category_id,
            date, 
            description
        )
    
    def get_transactions(self, user, filters=None):
        """
        Get all transactions for a merchant with optional filters
        
        Args:
            user: User dict from JWT token (contains merchant_id)
            filters: Optional filters dict (type, category, start_date, end_date)
        
        Returns:
            list of transactions
        """
        # Check permission
        if not check_permission(user, 'transaction:read'):
            return []
        
        return self.transaction_model.get_transactions(user['merchant_id'], filters)
    
    def get_transaction_by_id(self, user, transaction_id):
        """
        Get a single transaction by ID with merchant filter
        
        Args:
            user: User dict from JWT token (contains merchant_id)
            transaction_id: Transaction ID
        
        Returns:
            (success, transaction_data or error_message)
        """
        # Check permission
        if not check_permission(user, 'transaction:read'):
            return False, "Anda tidak memiliki izin untuk melihat transaksi"
        
        transaction = self.transaction_model.get_transaction_by_id(user['merchant_id'], transaction_id)
        
        if transaction:
            return True, transaction
        else:
            return False, "Transaksi tidak ditemukan"
    
    def update_transaction(self, user, transaction_id, data):
        """
        Update a transaction with merchant filter and audit trail
        
        Args:
            user: User dict from JWT token (contains _id, merchant_id, name)
            transaction_id: Transaction ID
            data: Update data dict (category_id or category name for backward compatibility)
        
        Returns:
            (success, updated_transaction or error_message)
        """
        # Check permission
        if not check_permission(user, 'transaction:update'):
            return False, "Anda tidak memiliki izin untuk mengubah transaksi"
        
        # Handle backward compatibility: convert category name to category_id if needed
        if 'category' in data and 'category_id' not in data:
            category_name = data.get('category', '')
            transaction_type = data.get('type', '')
            
            if category_name and transaction_type:
                # Find category by name and type
                success, categories = self.category_service.get_categories(user, category_type=transaction_type, include_inactive=False)
                if success:
                    # Find matching category
                    for cat in categories:
                        if cat['name'] == category_name:
                            data['category_id'] = cat['id']
                            break
            
            # Remove old 'category' field to avoid confusion
            if 'category_id' in data:
                del data['category']
        
        # Update transaction with audit trail
        success, message = self.transaction_model.update_transaction(
            user['merchant_id'], 
            user['_id'], 
            user['name'], 
            transaction_id, 
            data
        )
        
        if not success:
            return False, message
        
        # Get updated transaction
        transaction = self.transaction_model.get_transaction_by_id(user['merchant_id'], transaction_id)
        
        if transaction:
            return True, transaction
        else:
            return False, "Transaksi berhasil diupdate tapi gagal mengambil data terbaru"
    
    def delete_transaction(self, user, transaction_id):
        """
        Delete a transaction with merchant filter
        
        Args:
            user: User dict from JWT token (contains merchant_id)
            transaction_id: Transaction ID
        
        Returns:
            (success, message)
        """
        # Check permission
        if not check_permission(user, 'transaction:delete'):
            return False, "Anda tidak memiliki izin untuk menghapus transaksi"
        
        return self.transaction_model.delete_transaction(user['merchant_id'], transaction_id)
    
    def get_summary(self, user, filters=None):
        """
        Get financial summary for a merchant
        
        Args:
            user: User dict from JWT token (contains merchant_id)
            filters: Optional filters (start_date, end_date)
        
        Returns:
            summary dict with totals and breakdowns
        """
        # Check permission
        if not check_permission(user, 'dashboard:read'):
            return {
                "total_income": 0,
                "total_expense": 0,
                "balance": 0,
                "income_by_category": {},
                "expense_by_category": {},
                "transaction_count": 0,
                "period": {
                    "start_date": filters.get('start_date') if filters else None,
                    "end_date": filters.get('end_date') if filters else None
                }
            }
        
        # Get all transactions with filters
        transactions = self.transaction_model.get_transactions(user['merchant_id'], filters)
        
        # Initialize summary
        summary = {
            "total_income": 0,
            "total_expense": 0,
            "balance": 0,
            "income_by_category": {},
            "expense_by_category": {},
            "transaction_count": len(transactions),
            "income_count": 0,
            "expense_count": 0,
            "period": {
                "start_date": filters.get('start_date') if filters else None,
                "end_date": filters.get('end_date') if filters else None
            }
        }
        
        # Calculate totals and breakdowns
        for trans in transactions:
            amount = trans['amount']
            category = trans['category']
            trans_type = trans['type']
            
            if trans_type == 'income':
                summary['total_income'] += amount
                summary['income_count'] += 1
                summary['income_by_category'][category] = summary['income_by_category'].get(category, 0) + amount
            elif trans_type == 'expense':
                summary['total_expense'] += amount
                summary['expense_count'] += 1
                summary['expense_by_category'][category] = summary['expense_by_category'].get(category, 0) + amount
        
        # Calculate balance
        summary['balance'] = summary['total_income'] - summary['total_expense']
        
        return summary
    
    def get_summary_by_period(self, user, period_type, date=None):
        """
        Get financial summary by period (daily, weekly, monthly, yearly)
        
        Args:
            user: User dict from JWT token (contains merchant_id)
            period_type: 'daily', 'weekly', 'monthly', or 'yearly'
            date: Optional date string (ISO format), defaults to today
        
        Returns:
            (success, summary_data or error_message)
        """
        # Parse date or use today
        if date:
            try:
                target_date = datetime.fromisoformat(date.replace('Z', '+00:00'))
            except ValueError:
                return False, "Format tanggal tidak valid"
        else:
            target_date = datetime.now()
        
        # Calculate date range based on period type
        if period_type == 'daily':
            start_date = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date + timedelta(days=1) - timedelta(microseconds=1)
            period_label = start_date.strftime('%Y-%m-%d')
        
        elif period_type == 'weekly':
            # Start from Monday of the week
            start_date = target_date - timedelta(days=target_date.weekday())
            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date + timedelta(days=7) - timedelta(microseconds=1)
            period_label = f"Week {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}"
        
        elif period_type == 'monthly':
            start_date = target_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            # Get last day of month
            if start_date.month == 12:
                end_date = start_date.replace(year=start_date.year + 1, month=1, day=1) - timedelta(microseconds=1)
            else:
                end_date = start_date.replace(month=start_date.month + 1, day=1) - timedelta(microseconds=1)
            period_label = start_date.strftime('%B %Y')
        
        elif period_type == 'yearly':
            start_date = target_date.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date.replace(year=start_date.year + 1) - timedelta(microseconds=1)
            period_label = start_date.strftime('%Y')
        
        else:
            return False, "Tipe period harus 'daily', 'weekly', 'monthly', atau 'yearly'"
        
        # Get summary for the period
        filters = {
            'start_date': start_date.isoformat(),
            'end_date': end_date.isoformat()
        }
        
        summary = self.get_summary(user, filters)
        summary['period_type'] = period_type
        summary['period_label'] = period_label
        summary['period']['start_date'] = start_date.isoformat()
        summary['period']['end_date'] = end_date.isoformat()
        
        return True, summary
    
    def get_trends(self, user, period_type='monthly', count=6):
        """
        Get financial trends over multiple periods
        
        Args:
            user: User dict from JWT token (contains merchant_id)
            period_type: 'daily', 'weekly', 'monthly', or 'yearly'
            count: Number of periods to include
        
        Returns:
            (success, trends_data or error_message)
        """
        trends = []
        current_date = datetime.now()
        
        for i in range(count):
            # Calculate date for each period
            if period_type == 'daily':
                period_date = current_date - timedelta(days=i)
            elif period_type == 'weekly':
                period_date = current_date - timedelta(weeks=i)
            elif period_type == 'monthly':
                # Go back i months
                month = current_date.month - i
                year = current_date.year
                while month <= 0:
                    month += 12
                    year -= 1
                period_date = current_date.replace(year=year, month=month, day=1)
            elif period_type == 'yearly':
                period_date = current_date.replace(year=current_date.year - i, month=1, day=1)
            else:
                return False, "Tipe period harus 'daily', 'weekly', 'monthly', atau 'yearly'"
            
            # Get summary for this period
            success, summary = self.get_summary_by_period(user, period_type, period_date.isoformat())
            
            if success:
                trends.append({
                    "period": summary['period_label'],
                    "total_income": summary['total_income'],
                    "total_expense": summary['total_expense'],
                    "balance": summary['balance'],
                    "transaction_count": summary['transaction_count']
                })
        
        # Reverse to show oldest first
        trends.reverse()
        
        return True, {
            "period_type": period_type,
            "count": count,
            "trends": trends
        }
    
    def get_categories(self, user):
        """
        Get all available categories from database (default + merchant-specific)
        
        Args:
            user: User dict from JWT token (contains merchant_id, role)
        
        Returns:
            (success, categories or error_message)
        """
        return self.category_service.get_categories(user, category_type=None, include_inactive=False)
    
    def get_statistics(self, user):
        """
        Get overall statistics for merchant
        
        Args:
            user: User dict from JWT token (contains merchant_id)
        
        Returns:
            statistics dict
        """
        # Check permission
        if not check_permission(user, 'dashboard:read'):
            return {
                "total_transactions": 0,
                "total_income": 0,
                "total_expense": 0,
                "balance": 0,
                "average_income": 0,
                "average_expense": 0,
                "largest_income": None,
                "largest_expense": None,
                "most_frequent_income_category": None,
                "most_frequent_expense_category": None
            }
        
        # Get all transactions
        all_transactions = self.transaction_model.get_transactions(user['merchant_id'])
        
        if not all_transactions:
            return {
                "total_transactions": 0,
                "total_income": 0,
                "total_expense": 0,
                "balance": 0,
                "average_income": 0,
                "average_expense": 0,
                "largest_income": None,
                "largest_expense": None,
                "most_frequent_income_category": None,
                "most_frequent_expense_category": None
            }
        
        # Calculate statistics
        total_income = 0
        total_expense = 0
        income_count = 0
        expense_count = 0
        largest_income = None
        largest_expense = None
        income_categories = defaultdict(int)
        expense_categories = defaultdict(int)
        
        for trans in all_transactions:
            amount = trans['amount']
            category = trans['category']
            
            if trans['type'] == 'income':
                total_income += amount
                income_count += 1
                income_categories[category] += 1
                
                if largest_income is None or amount > largest_income['amount']:
                    largest_income = {
                        "amount": amount,
                        "category": category,
                        "date": trans['date']
                    }
            
            elif trans['type'] == 'expense':
                total_expense += amount
                expense_count += 1
                expense_categories[category] += 1
                
                if largest_expense is None or amount > largest_expense['amount']:
                    largest_expense = {
                        "amount": amount,
                        "category": category,
                        "date": trans['date']
                    }
        
        # Find most frequent categories
        most_frequent_income = max(income_categories.items(), key=lambda x: x[1])[0] if income_categories else None
        most_frequent_expense = max(expense_categories.items(), key=lambda x: x[1])[0] if expense_categories else None
        
        return {
            "total_transactions": len(all_transactions),
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": total_income - total_expense,
            "average_income": total_income / income_count if income_count > 0 else 0,
            "average_expense": total_expense / expense_count if expense_count > 0 else 0,
            "largest_income": largest_income,
            "largest_expense": largest_expense,
            "most_frequent_income_category": most_frequent_income,
            "most_frequent_expense_category": most_frequent_expense
        }

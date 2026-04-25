"""
Report Service
Handles report generation and data aggregation for financial reports
"""

from datetime import datetime, timedelta
from bson import ObjectId
from utils.db import get_db
from services.finance_service import FinanceService
from utils.rbac import check_permission

class ReportService:
    """Service for handling report operations"""
    
    def __init__(self):
        self.db = get_db()
        self.finance_service = FinanceService()
        self.transaction_collection = self.db.transactions
    
    def get_monthly_report(self, user, year=None, month=None):
        """
        Get monthly report with comparison to previous month
        
        Args:
            user: User dict from JWT token (contains _id, merchant_id, name, role)
            year: Year (default: current year)
            month: Month (default: current month)
        
        Returns:
            dict with monthly report data
        """
        # Check permission
        if not check_permission(user, 'reports:read'):
            return None
        
        try:
            # Default to current month if not specified
            now = datetime.utcnow()
            if year is None:
                year = now.year
            if month is None:
                month = now.month
            
            # Calculate date ranges
            current_start = datetime(year, month, 1)
            if month == 12:
                current_end = datetime(year + 1, 1, 1)
            else:
                current_end = datetime(year, month + 1, 1)
            
            # Previous month
            if month == 1:
                prev_start = datetime(year - 1, 12, 1)
                prev_end = datetime(year, 1, 1)
            else:
                prev_start = datetime(year, month - 1, 1)
                prev_end = datetime(year, month, 1)
            
            # Get current month data
            current_data = self._get_period_data(user, current_start, current_end)
            
            # Get previous month data
            prev_data = self._get_period_data(user, prev_start, prev_end)
            
            # Calculate changes
            income_change = self._calculate_percentage_change(
                prev_data['total_income'],
                current_data['total_income']
            )
            expense_change = self._calculate_percentage_change(
                prev_data['total_expense'],
                current_data['total_expense']
            )
            balance_change = self._calculate_percentage_change(
                prev_data['balance'],
                current_data['balance']
            )
            
            # Calculate savings rate
            savings_rate = 0
            if current_data['total_income'] > 0:
                savings_rate = (current_data['balance'] / current_data['total_income']) * 100
            
            return {
                "period": {
                    "year": year,
                    "month": month,
                    "month_name": current_start.strftime("%B"),
                    "start_date": current_start.isoformat(),
                    "end_date": current_end.isoformat()
                },
                "current": current_data,
                "previous": prev_data,
                "changes": {
                    "income_change": income_change,
                    "expense_change": expense_change,
                    "balance_change": balance_change
                },
                "savings_rate": round(savings_rate, 2)
            }
        
        except Exception as e:
            print(f"Error getting monthly report: {e}")
            return None
    
    def get_yearly_report(self, user, year=None):
        """
        Get yearly report with month-by-month breakdown
        
        Args:
            user: User dict from JWT token (contains _id, merchant_id, name, role)
            year: Year (default: current year)
        
        Returns:
            dict with yearly report data
        """
        # Check permission
        if not check_permission(user, 'reports:read'):
            return None
        
        try:
            # Default to current year if not specified
            if year is None:
                year = datetime.utcnow().year
            
            # Get data for each month
            monthly_data = []
            total_income = 0
            total_expense = 0
            
            for month in range(1, 13):
                start_date = datetime(year, month, 1)
                if month == 12:
                    end_date = datetime(year + 1, 1, 1)
                else:
                    end_date = datetime(year, month + 1, 1)
                
                month_data = self._get_period_data(user, start_date, end_date)
                month_data['month'] = month
                month_data['month_name'] = start_date.strftime("%B")
                
                monthly_data.append(month_data)
                total_income += month_data['total_income']
                total_expense += month_data['total_expense']
            
            # Find best and worst months
            best_month = max(monthly_data, key=lambda x: x['balance'])
            worst_month = min(monthly_data, key=lambda x: x['balance'])
            
            # Find highest income and expense months
            highest_income_month = max(monthly_data, key=lambda x: x['total_income'])
            highest_expense_month = max(monthly_data, key=lambda x: x['total_expense'])
            
            # Calculate total transaction counts
            total_income_count = sum(m.get('income_count', 0) for m in monthly_data)
            total_expense_count = sum(m.get('expense_count', 0) for m in monthly_data)
            total_transaction_count = total_income_count + total_expense_count
            
            # Calculate average monthly income/expense
            avg_income = total_income / 12
            avg_expense = total_expense / 12
            
            # Calculate savings rate
            savings_rate = 0
            if total_income > 0:
                savings_rate = ((total_income - total_expense) / total_income) * 100
            
            # Get top selling products
            top_products = self._get_top_products(user, year)
            
            # Get all transactions for the year
            all_transactions = self._get_year_transactions(user, year)
            
            # Get all transaction details for the year
            all_transaction_details = self._get_year_transaction_details(user, year)
            
            return {
                "year": year,
                "summary": {
                    "total_income": total_income,
                    "total_expense": total_expense,
                    "balance": total_income - total_expense,
                    "income_count": total_income_count,
                    "expense_count": total_expense_count,
                    "transaction_count": total_transaction_count,
                    "average_monthly_income": round(avg_income, 2),
                    "average_monthly_expense": round(avg_expense, 2),
                    "savings_rate": round(savings_rate, 2)
                },
                "monthly_breakdown": monthly_data,
                "best_month": {
                    "month": best_month['month'],
                    "month_name": best_month['month_name'],
                    "balance": best_month['balance']
                },
                "worst_month": {
                    "month": worst_month['month'],
                    "month_name": worst_month['month_name'],
                    "balance": worst_month['balance']
                },
                "highest_income_month": {
                    "month": highest_income_month['month'],
                    "month_name": highest_income_month['month_name'],
                    "amount": highest_income_month['total_income']
                },
                "highest_expense_month": {
                    "month": highest_expense_month['month'],
                    "month_name": highest_expense_month['month_name'],
                    "amount": highest_expense_month['total_expense']
                },
                "top_products": top_products,
                "transactions": all_transactions,
                "transaction_details": all_transaction_details
            }
        
        except Exception as e:
            print(f"Error getting yearly report: {e}")
            return None
    
    def get_category_analysis(self, user, start_date=None, end_date=None):
        """
        Get detailed category analysis
        
        Args:
            user: User dict from JWT token (contains _id, merchant_id, name, role)
            start_date: Start date (default: 30 days ago)
            end_date: End date (default: now)
        
        Returns:
            dict with category analysis
        """
        # Check permission
        if not check_permission(user, 'reports:read'):
            return None
        
        try:
            # Default date range: last 30 days
            if end_date is None:
                end_date = datetime.utcnow()
            if start_date is None:
                start_date = end_date - timedelta(days=30)
            
            # Get transactions in date range
            transactions = list(
                self.transaction_collection.find({
                    "merchant_id": ObjectId(user['merchant_id']),
                    "date": {
                        "$gte": start_date,
                        "$lt": end_date
                    }
                })
            )
            
            # Analyze by category
            income_categories = {}
            expense_categories = {}
            
            for trans in transactions:
                category = trans['category']
                amount = trans['amount']
                trans_type = trans['type']
                
                if trans_type == 'income':
                    if category not in income_categories:
                        income_categories[category] = {
                            'total': 0,
                            'count': 0,
                            'average': 0,
                            'percentage': 0
                        }
                    income_categories[category]['total'] += amount
                    income_categories[category]['count'] += 1
                else:
                    if category not in expense_categories:
                        expense_categories[category] = {
                            'total': 0,
                            'count': 0,
                            'average': 0,
                            'percentage': 0
                        }
                    expense_categories[category]['total'] += amount
                    expense_categories[category]['count'] += 1
            
            # Calculate totals
            total_income = sum(cat['total'] for cat in income_categories.values())
            total_expense = sum(cat['total'] for cat in expense_categories.values())
            
            # Calculate percentages and averages
            for category in income_categories:
                cat_data = income_categories[category]
                cat_data['average'] = round(cat_data['total'] / cat_data['count'], 2)
                if total_income > 0:
                    cat_data['percentage'] = round((cat_data['total'] / total_income) * 100, 2)
            
            for category in expense_categories:
                cat_data = expense_categories[category]
                cat_data['average'] = round(cat_data['total'] / cat_data['count'], 2)
                if total_expense > 0:
                    cat_data['percentage'] = round((cat_data['total'] / total_expense) * 100, 2)
            
            # Find top categories (check length to avoid error on empty dict)
            top_income_category = max(income_categories.items(), key=lambda x: x[1]['total'])[0] if len(income_categories) > 0 else None
            top_expense_category = max(expense_categories.items(), key=lambda x: x[1]['total'])[0] if len(expense_categories) > 0 else None
            
            return {
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "days": (end_date - start_date).days
                },
                "summary": {
                    "total_income": total_income,
                    "total_expense": total_expense,
                    "balance": total_income - total_expense,
                    "transaction_count": len(transactions)
                },
                "income_categories": income_categories,
                "expense_categories": expense_categories,
                "top_categories": {
                    "income": top_income_category,
                    "expense": top_expense_category
                }
            }
        
        except Exception as e:
            print(f"Error getting category analysis: {e}")
            return None
    
    def _get_year_transactions(self, user, year):
        """
        Get all transactions for the year
        
        Args:
            user: User dict from JWT token
            year: Year
            
        Returns:
            list of transactions
        """
        try:
            start_date = datetime(year, 1, 1)
            end_date = datetime(year + 1, 1, 1)
            
            transactions = list(
                self.transaction_collection.find({
                    "merchant_id": ObjectId(user['merchant_id']),
                    "date": {
                        "$gte": start_date,
                        "$lt": end_date
                    }
                }).sort("date", 1)  # Sort by date ascending
            )
            
            # Format transactions
            formatted_transactions = []
            for trans in transactions:
                formatted_transactions.append({
                    "id": str(trans['_id']),
                    "date": trans['date'].strftime("%Y-%m-%d"),
                    "type": trans['type'],
                    "category": trans['category'],
                    "description": trans.get('description', ''),
                    "amount": trans['amount']
                })
            
            return formatted_transactions
            
        except Exception as e:
            print(f"Error getting year transactions: {e}")
            return []
    
    def _get_year_transaction_details(self, user, year):
        """
        Get all transaction details for the year
        
        Args:
            user: User dict from JWT token
            year: Year
            
        Returns:
            list of transaction details
        """
        try:
            start_date = datetime(year, 1, 1)
            end_date = datetime(year + 1, 1, 1)
            
            # Aggregate transaction details with transaction info
            pipeline = [
                # Join with transactions
                {
                    "$lookup": {
                        "from": "transactions",
                        "localField": "transaction_id",
                        "foreignField": "_id",
                        "as": "transaction"
                    }
                },
                {"$unwind": "$transaction"},
                # Filter by merchant and date range
                {
                    "$match": {
                        "transaction.merchant_id": ObjectId(user['merchant_id']),
                        "transaction.date": {
                            "$gte": start_date,
                            "$lt": end_date
                        }
                    }
                },
                # Sort by date
                {"$sort": {"transaction.date": 1}}
            ]
            
            results = list(self.db.transaction_details.aggregate(pipeline))
            
            # Format results
            formatted_details = []
            for item in results:
                formatted_details.append({
                    "transaction_id": str(item['transaction_id']),
                    "transaction_date": item['transaction']['date'].strftime("%Y-%m-%d"),
                    "transaction_amount": item['transaction']['amount'],
                    "product_name": item['product_name'],
                    "product_price": item['product_price'],
                    "quantity": item['quantity'],
                    "subtotal": item['subtotal']
                })
            
            return formatted_details
            
        except Exception as e:
            print(f"Error getting year transaction details: {e}")
            return []
    
    def _get_top_products(self, user, year):
        """
        Get top selling products for the year
        
        Args:
            user: User dict from JWT token
            year: Year
            
        Returns:
            list of top products
        """
        try:
            start_date = datetime(year, 1, 1)
            end_date = datetime(year + 1, 1, 1)
            
            # Aggregate product sales from transaction_details
            pipeline = [
                # Join with transactions to filter by merchant and date
                {
                    "$lookup": {
                        "from": "transactions",
                        "localField": "transaction_id",
                        "foreignField": "_id",
                        "as": "transaction"
                    }
                },
                {"$unwind": "$transaction"},
                # Filter by merchant and date range
                {
                    "$match": {
                        "transaction.merchant_id": ObjectId(user['merchant_id']),
                        "transaction.date": {
                            "$gte": start_date,
                            "$lt": end_date
                        }
                    }
                },
                # Group by product
                {
                    "$group": {
                        "_id": "$product_id",
                        "product_name": {"$first": "$product_name"},
                        "total_quantity": {"$sum": "$quantity"},
                        "total_revenue": {"$sum": "$subtotal"},
                        "transaction_count": {"$sum": 1}
                    }
                },
                # Sort by revenue
                {"$sort": {"total_revenue": -1}},
                # Limit to top 10
                {"$limit": 10}
            ]
            
            results = list(self.db.transaction_details.aggregate(pipeline))
            
            # Format results
            top_products = []
            for item in results:
                top_products.append({
                    "product_id": str(item['_id']),
                    "product_name": item['product_name'],
                    "quantity_sold": item['total_quantity'],
                    "revenue": item['total_revenue'],
                    "transaction_count": item['transaction_count']
                })
            
            return top_products
            
        except Exception as e:
            print(f"Error getting top products: {e}")
            return []
    
    def _get_period_data(self, user, start_date, end_date):
        """
        Get transaction data for a specific period
        
        Args:
            user: User dict from JWT token (contains _id, merchant_id, name, role)
            start_date: Start date
            end_date: End date
        
        Returns:
            dict with period data
        """
        try:
            transactions = list(
                self.transaction_collection.find({
                    "merchant_id": ObjectId(user['merchant_id']),
                    "date": {
                        "$gte": start_date,
                        "$lt": end_date
                    }
                })
            )
            
            total_income = 0
            total_expense = 0
            income_count = 0
            expense_count = 0
            income_by_category = {}
            expense_by_category = {}
            
            for trans in transactions:
                amount = trans['amount']
                category = trans['category']
                
                if trans['type'] == 'income':
                    total_income += amount
                    income_count += 1
                    income_by_category[category] = income_by_category.get(category, 0) + amount
                else:
                    total_expense += amount
                    expense_count += 1
                    expense_by_category[category] = expense_by_category.get(category, 0) + amount
            
            return {
                "total_income": total_income,
                "total_expense": total_expense,
                "balance": total_income - total_expense,
                "transaction_count": len(transactions),
                "income_count": income_count,
                "expense_count": expense_count,
                "income_by_category": income_by_category,
                "expense_by_category": expense_by_category
            }
        
        except Exception as e:
            print(f"Error getting period data: {e}")
            return {
                "total_income": 0,
                "total_expense": 0,
                "balance": 0,
                "transaction_count": 0,
                "income_count": 0,
                "expense_count": 0,
                "income_by_category": {},
                "expense_by_category": {}
            }
    
    def _calculate_percentage_change(self, old_value, new_value):
        """
        Calculate percentage change between two values
        
        Args:
            old_value: Old value
            new_value: New value
        
        Returns:
            float: Percentage change
        """
        if old_value == 0:
            return 100.0 if new_value > 0 else 0.0
        
        change = ((new_value - old_value) / old_value) * 100
        return round(change, 2)

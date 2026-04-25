"""
Chatbot Tool Functions
Defines tool functions for Gemini Function Calling
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from bson import ObjectId
from utils.db import get_db


class ChatbotTools:
    """Tool functions for chatbot to call"""
    
    def __init__(self):
        self.db = get_db()
    
    @staticmethod
    def get_tool_definitions():
        """
        Get tool definitions for Gemini Function Calling
        
        Returns:
            list: Tool definitions in Gemini format
        """
        return [
            {
                "name": "get_financial_summary",
                "description": "Mendapatkan ringkasan keuangan untuk periode tertentu. Gunakan ini ketika user bertanya tentang total pemasukan, pengeluaran, atau saldo untuk periode spesifik.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "period_type": {
                            "type": "string",
                            "enum": ["daily", "weekly", "monthly", "yearly", "all"],
                            "description": "Tipe periode: daily (hari ini), weekly (minggu ini), monthly (bulan ini/bulan tertentu), yearly (tahun ini/tahun tertentu), all (semua data)"
                        },
                        "period_date": {
                            "type": "string",
                            "description": "Tanggal untuk periode dalam format ISO (YYYY-MM-DD). Untuk 'bulan ini' gunakan tanggal hari ini. Untuk bulan tertentu gunakan tanggal 1 bulan tersebut (misal: 2024-10-01 untuk Oktober 2024)."
                        },
                        "include_categories": {
                            "type": "boolean",
                            "description": "Apakah menyertakan breakdown per kategori",
                            "default": True
                        }
                    },
                    "required": ["period_type"]
                }
            },
            {
                "name": "compare_periods",
                "description": "Membandingkan data keuangan antara dua periode. Gunakan ini ketika user ingin membandingkan periode (misal: 'bulan ini vs bulan lalu', 'oktober vs september').",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "period1_type": {
                            "type": "string",
                            "enum": ["daily", "weekly", "monthly", "yearly"],
                            "description": "Tipe periode pertama"
                        },
                        "period1_date": {
                            "type": "string",
                            "description": "Tanggal periode pertama (ISO format YYYY-MM-DD)"
                        },
                        "period2_type": {
                            "type": "string",
                            "enum": ["daily", "weekly", "monthly", "yearly"],
                            "description": "Tipe periode kedua"
                        },
                        "period2_date": {
                            "type": "string",
                            "description": "Tanggal periode kedua (ISO format YYYY-MM-DD)"
                        }
                    },
                    "required": ["period1_type", "period1_date", "period2_type", "period2_date"]
                }
            },
            {
                "name": "get_category_breakdown",
                "description": "Mendapatkan breakdown pengeluaran atau pemasukan per kategori. Gunakan ini ketika user bertanya tentang kategori pengeluaran/pemasukan terbesar atau ingin melihat detail per kategori.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "transaction_type": {
                            "type": "string",
                            "enum": ["income", "expense", "both"],
                            "description": "Tipe transaksi: income (pemasukan), expense (pengeluaran), both (keduanya)"
                        },
                        "period_type": {
                            "type": "string",
                            "enum": ["monthly", "yearly", "all"],
                            "description": "Periode untuk breakdown",
                            "default": "all"
                        },
                        "period_date": {
                            "type": "string",
                            "description": "Tanggal periode (ISO format). Optional, jika tidak ada gunakan semua data."
                        },
                        "sort_by": {
                            "type": "string",
                            "enum": ["amount", "count"],
                            "description": "Urutkan berdasarkan: amount (jumlah rupiah) atau count (jumlah transaksi)",
                            "default": "amount"
                        }
                    },
                    "required": ["transaction_type"]
                }
            },
            {
                "name": "get_top_transactions",
                "description": "Mendapatkan transaksi terbesar atau terkecil. Gunakan ini ketika user bertanya tentang pengeluaran/pemasukan terbesar atau terkecil.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "transaction_type": {
                            "type": "string",
                            "enum": ["income", "expense"],
                            "description": "Tipe transaksi"
                        },
                        "sort_order": {
                            "type": "string",
                            "enum": ["highest", "lowest"],
                            "description": "Urutan: highest (terbesar) atau lowest (terkecil)",
                            "default": "highest"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Jumlah transaksi yang ditampilkan",
                            "default": 5,
                            "minimum": 1,
                            "maximum": 20
                        },
                        "period_type": {
                            "type": "string",
                            "enum": ["monthly", "yearly", "all"],
                            "description": "Periode transaksi",
                            "default": "all"
                        },
                        "period_date": {
                            "type": "string",
                            "description": "Tanggal periode (ISO format). Optional."
                        }
                    },
                    "required": ["transaction_type"]
                }
            },
            {
                "name": "calculate_trend",
                "description": "Menghitung trend pemasukan/pengeluaran dalam beberapa periode terakhir. Gunakan ini ketika user ingin melihat trend atau pola dalam beberapa bulan/periode terakhir.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "metric": {
                            "type": "string",
                            "enum": ["income", "expense", "balance"],
                            "description": "Metrik yang dihitung: income (pemasukan), expense (pengeluaran), balance (saldo)"
                        },
                        "period_type": {
                            "type": "string",
                            "enum": ["monthly", "quarterly"],
                            "description": "Tipe periode untuk trend",
                            "default": "monthly"
                        },
                        "num_periods": {
                            "type": "integer",
                            "description": "Jumlah periode yang dihitung (misal: 6 untuk 6 bulan terakhir)",
                            "default": 6,
                            "minimum": 2,
                            "maximum": 12
                        }
                    },
                    "required": ["metric"]
                }
            }
        ]
    
    def get_financial_summary(
        self, 
        user_id: str, 
        period_type: str = "all",
        period_date: Optional[str] = None,
        include_categories: bool = True
    ) -> Dict[str, Any]:
        """
        Get financial summary for a specific period
        
        Args:
            user_id: User ID
            period_type: Type of period (daily, weekly, monthly, yearly, all)
            period_date: Date for the period (ISO format)
            include_categories: Include category breakdown
        
        Returns:
            dict: Financial summary
        """
        try:
            # Get user data
            user_doc = self.db.users.find_one({"_id": ObjectId(user_id)})
            if not user_doc:
                return {"error": "User not found"}
            
            merchant_id = user_doc.get('merchant_id')
            
            # Build query
            query = {"merchant_id": ObjectId(merchant_id)}
            
            # Add date filter based on period
            if period_type != "all" and period_date:
                date_obj = datetime.fromisoformat(period_date)
                
                if period_type == "daily":
                    start_date = date_obj.replace(hour=0, minute=0, second=0)
                    end_date = start_date + timedelta(days=1)
                elif period_type == "weekly":
                    # Start of week (Monday)
                    start_date = date_obj - timedelta(days=date_obj.weekday())
                    end_date = start_date + timedelta(days=7)
                elif period_type == "monthly":
                    start_date = date_obj.replace(day=1, hour=0, minute=0, second=0)
                    # Last day of month
                    if date_obj.month == 12:
                        end_date = date_obj.replace(year=date_obj.year + 1, month=1, day=1)
                    else:
                        end_date = date_obj.replace(month=date_obj.month + 1, day=1)
                elif period_type == "yearly":
                    start_date = date_obj.replace(month=1, day=1, hour=0, minute=0, second=0)
                    end_date = date_obj.replace(year=date_obj.year + 1, month=1, day=1)
                
                query["date"] = {"$gte": start_date, "$lt": end_date}
            
            # Get transactions
            transactions = list(self.db.transactions.find(query))
            
            # Calculate summary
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
                    if include_categories:
                        income_by_category[category] = income_by_category.get(category, 0) + amount
                else:
                    total_expense += amount
                    expense_count += 1
                    if include_categories:
                        expense_by_category[category] = expense_by_category.get(category, 0) + amount
            
            result = {
                "period_type": period_type,
                "period_date": period_date,
                "total_income": total_income,
                "total_expense": total_expense,
                "balance": total_income - total_expense,
                "transaction_count": len(transactions),
                "income_count": income_count,
                "expense_count": expense_count
            }
            
            if include_categories:
                result["income_by_category"] = income_by_category
                result["expense_by_category"] = expense_by_category
            
            return result
            
        except Exception as e:
            return {"error": str(e)}
    
    def compare_periods(
        self,
        user_id: str,
        period1_type: str,
        period1_date: str,
        period2_type: str,
        period2_date: str
    ) -> Dict[str, Any]:
        """
        Compare financial data between two periods
        
        Args:
            user_id: User ID
            period1_type: Type of first period
            period1_date: Date of first period
            period2_type: Type of second period
            period2_date: Date of second period
        
        Returns:
            dict: Comparison data
        """
        try:
            # Get data for both periods
            period1_data = self.get_financial_summary(user_id, period1_type, period1_date, True)
            period2_data = self.get_financial_summary(user_id, period2_type, period2_date, True)
            
            if "error" in period1_data or "error" in period2_data:
                return {"error": "Failed to get period data"}
            
            # Calculate differences
            income_diff = period1_data['total_income'] - period2_data['total_income']
            expense_diff = period1_data['total_expense'] - period2_data['total_expense']
            balance_diff = period1_data['balance'] - period2_data['balance']
            
            # Calculate percentage changes
            income_pct = (income_diff / period2_data['total_income'] * 100) if period2_data['total_income'] > 0 else 0
            expense_pct = (expense_diff / period2_data['total_expense'] * 100) if period2_data['total_expense'] > 0 else 0
            
            return {
                "period1": period1_data,
                "period2": period2_data,
                "comparison": {
                    "income_diff": income_diff,
                    "income_pct_change": round(income_pct, 2),
                    "expense_diff": expense_diff,
                    "expense_pct_change": round(expense_pct, 2),
                    "balance_diff": balance_diff
                }
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_category_breakdown(
        self,
        user_id: str,
        transaction_type: str,
        period_type: str = "all",
        period_date: Optional[str] = None,
        sort_by: str = "amount"
    ) -> Dict[str, Any]:
        """
        Get category breakdown for transactions
        
        Args:
            user_id: User ID
            transaction_type: Type of transaction (income, expense, both)
            period_type: Period type
            period_date: Period date
            sort_by: Sort by amount or count
        
        Returns:
            dict: Category breakdown
        """
        try:
            # Get financial summary with categories
            summary = self.get_financial_summary(user_id, period_type, period_date, True)
            
            if "error" in summary:
                return summary
            
            result = {
                "period_type": period_type,
                "period_date": period_date,
                "transaction_type": transaction_type
            }
            
            if transaction_type in ["income", "both"]:
                income_cats = summary.get("income_by_category", {})
                # Sort categories
                sorted_income = sorted(
                    income_cats.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
                result["income_categories"] = [
                    {"category": cat, "amount": amt, "percentage": round(amt / summary['total_income'] * 100, 2) if summary['total_income'] > 0 else 0}
                    for cat, amt in sorted_income
                ]
            
            if transaction_type in ["expense", "both"]:
                expense_cats = summary.get("expense_by_category", {})
                # Sort categories
                sorted_expense = sorted(
                    expense_cats.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
                result["expense_categories"] = [
                    {"category": cat, "amount": amt, "percentage": round(amt / summary['total_expense'] * 100, 2) if summary['total_expense'] > 0 else 0}
                    for cat, amt in sorted_expense
                ]
            
            return result
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_top_transactions(
        self,
        user_id: str,
        transaction_type: str,
        sort_order: str = "highest",
        limit: int = 5,
        period_type: str = "all",
        period_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get top transactions
        
        Args:
            user_id: User ID
            transaction_type: Type of transaction
            sort_order: Sort order (highest or lowest)
            limit: Number of transactions
            period_type: Period type
            period_date: Period date
        
        Returns:
            dict: Top transactions
        """
        try:
            # Get user data
            user_doc = self.db.users.find_one({"_id": ObjectId(user_id)})
            if not user_doc:
                return {"error": "User not found"}
            
            merchant_id = user_doc.get('merchant_id')
            
            # Build query
            query = {
                "merchant_id": ObjectId(merchant_id),
                "type": transaction_type
            }
            
            # Add date filter
            if period_type != "all" and period_date:
                date_obj = datetime.fromisoformat(period_date)
                
                if period_type == "monthly":
                    start_date = date_obj.replace(day=1)
                    if date_obj.month == 12:
                        end_date = date_obj.replace(year=date_obj.year + 1, month=1, day=1)
                    else:
                        end_date = date_obj.replace(month=date_obj.month + 1, day=1)
                elif period_type == "yearly":
                    start_date = date_obj.replace(month=1, day=1)
                    end_date = date_obj.replace(year=date_obj.year + 1, month=1, day=1)
                
                query["date"] = {"$gte": start_date, "$lt": end_date}
            
            # Get transactions
            sort_direction = -1 if sort_order == "highest" else 1
            transactions = list(
                self.db.transactions.find(query)
                .sort("amount", sort_direction)
                .limit(limit)
            )
            
            # Format results
            result_transactions = []
            for trans in transactions:
                result_transactions.append({
                    "date": trans['date'].strftime("%Y-%m-%d"),
                    "category": trans['category'],
                    "description": trans.get('description', ''),
                    "amount": trans['amount']
                })
            
            return {
                "transaction_type": transaction_type,
                "sort_order": sort_order,
                "period_type": period_type,
                "transactions": result_transactions
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def calculate_trend(
        self,
        user_id: str,
        metric: str,
        period_type: str = "monthly",
        num_periods: int = 6
    ) -> Dict[str, Any]:
        """
        Calculate trend for a metric over multiple periods
        
        Args:
            user_id: User ID
            metric: Metric to calculate (income, expense, balance)
            period_type: Period type (monthly, quarterly)
            num_periods: Number of periods
        
        Returns:
            dict: Trend data
        """
        try:
            # Get user data
            user_doc = self.db.users.find_one({"_id": ObjectId(user_id)})
            if not user_doc:
                return {"error": "User not found"}
            
            # Calculate periods
            periods = []
            current_date = datetime.now()
            
            for i in range(num_periods):
                if period_type == "monthly":
                    # Go back i months
                    period_date = current_date - timedelta(days=30 * i)
                    period_date = period_date.replace(day=1)
                elif period_type == "quarterly":
                    # Go back i quarters (3 months each)
                    period_date = current_date - timedelta(days=90 * i)
                    # Start of quarter
                    quarter_month = ((period_date.month - 1) // 3) * 3 + 1
                    period_date = period_date.replace(month=quarter_month, day=1)
                
                periods.append(period_date)
            
            # Reverse to get chronological order
            periods.reverse()
            
            # Get data for each period
            trend_data = []
            for period_date in periods:
                summary = self.get_financial_summary(
                    user_id,
                    period_type,
                    period_date.isoformat(),
                    False
                )
                
                if "error" not in summary:
                    value = 0
                    if metric == "income":
                        value = summary['total_income']
                    elif metric == "expense":
                        value = summary['total_expense']
                    elif metric == "balance":
                        value = summary['balance']
                    
                    trend_data.append({
                        "period": period_date.strftime("%Y-%m"),
                        "value": value
                    })
            
            # Calculate trend direction
            if len(trend_data) >= 2:
                first_value = trend_data[0]['value']
                last_value = trend_data[-1]['value']
                change = last_value - first_value
                pct_change = (change / first_value * 100) if first_value > 0 else 0
                
                if pct_change > 5:
                    trend_direction = "increasing"
                elif pct_change < -5:
                    trend_direction = "decreasing"
                else:
                    trend_direction = "stable"
            else:
                trend_direction = "unknown"
                pct_change = 0
            
            return {
                "metric": metric,
                "period_type": period_type,
                "num_periods": num_periods,
                "trend_direction": trend_direction,
                "percentage_change": round(pct_change, 2),
                "data": trend_data
            }
            
        except Exception as e:
            return {"error": str(e)}

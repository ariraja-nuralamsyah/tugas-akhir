"""
Chatbot Service
Handles chatbot business logic, AI integration, and knowledge base search
"""

from datetime import datetime, timedelta
from services.finance_service import FinanceService
from utils.gemini_client import generate_response, generate_response_with_tools
from utils.db import get_db
from utils.chatbot_tools import ChatbotTools
from config import Config

# Import Solr only if enabled
try:
    if Config.SOLR_ENABLED:
        from utils.solr_client import search_knowledge
    else:
        search_knowledge = None
except:
    search_knowledge = None

class ChatbotService:
    """Service for handling chatbot operations"""
    
    def __init__(self):
        self.finance_service = FinanceService()
        self.db = get_db()
        self.chat_collection = self.db.chat_history
        self.tools = ChatbotTools()
        self.current_user_id = None  # For tool execution context
        self._ensure_indexes()
    
    def _ensure_indexes(self):
        """Create necessary indexes for chat history collection"""
        try:
            self.chat_collection.create_index("user_id")
            self.chat_collection.create_index([("user_id", 1), ("timestamp", -1)])
            print("✓ Chat history indexes created successfully")
        except Exception as e:
            print(f"Note: Chat history indexes may already exist - {e}")
    
    def _detect_invalid_month_attempt(self, message):
        """
        Detect if user is trying to specify a month but using invalid name
        
        Patterns to detect:
        - "bulan [word]" where [word] is not a valid month
        - "dari [word] sampai" where [word] is not a valid month
        
        Returns:
            tuple: (is_invalid, invalid_word) or (False, None)
        """
        import re
        
        message_lower = message.lower()
        
        # Valid month names
        valid_months = {
            'januari', 'februari', 'maret', 'april', 'mei', 'juni',
            'juli', 'agustus', 'september', 'oktober', 'november', 'desember',
            'january', 'february', 'march', 'may', 'june', 'july',
            'august', 'october', 'november', 'december'
        }
        
        # Words that are valid in month context but not month names
        valid_context_words = {'ini', 'lalu', 'kemarin', 'sekarang', 'depan'}
        
        # Pattern 1: "bulan [word]"
        pattern1 = r'bulan\s+(\w+)'
        matches1 = re.findall(pattern1, message_lower)
        
        for word in matches1:
            if word not in valid_months and word not in valid_context_words:
                return True, word
        
        # Pattern 2: "dari [word] sampai" or "dari bulan [word]"
        pattern2 = r'dari\s+(?:bulan\s+)?(\w+)\s+(?:sampai|hingga)'
        matches2 = re.findall(pattern2, message_lower)
        
        for word in matches2:
            # Skip if it's "awal" (dari awal tahun)
            if word == 'awal':
                continue
            if word not in valid_months and word not in valid_context_words:
                return True, word
        
        return False, None
    
    def _detect_date_range_from_query(self, message):
        """
        Detect date range from query
        Handles patterns like:
        - "dari september sampai oktober"
        - "dari bulan agustus sampai bulan oktober"
        - "dari september sampai saat ini"
        - "dari awal tahun sampai sekarang"
        
        Returns:
            tuple: (start_date, end_date, range_label) or (None, None, None)
        """
        import re
        
        message_lower = message.lower()
        
        # Check for range indicators
        range_indicators = ['dari', 'sampai', 'hingga', 'until', 'to']
        has_range = any(word in message_lower for word in range_indicators)
        
        if not has_range:
            return None, None, None
        
        month_names = {
            'januari': 1, 'februari': 2, 'maret': 3, 'april': 4,
            'mei': 5, 'juni': 6, 'juli': 7, 'agustus': 8,
            'september': 9, 'oktober': 10, 'november': 11, 'desember': 12
        }
        
        # Pattern 1: "dari [bulan] sampai [bulan]"
        # Example: "dari september sampai oktober"
        pattern1 = r'dari\s+(?:bulan\s+)?(\w+)\s+(?:sampai|hingga)\s+(?:bulan\s+)?(\w+)'
        match1 = re.search(pattern1, message_lower)
        
        if match1:
            start_month_name = match1.group(1)
            end_month_name = match1.group(2)
            
            start_month = month_names.get(start_month_name)
            end_month = month_names.get(end_month_name)
            
            if start_month and end_month:
                current_year = datetime.now().year
                try:
                    start_date = datetime(current_year, start_month, 1)
                    # End date is last day of end month
                    if end_month == 12:
                        end_date = datetime(current_year, 12, 31)
                    else:
                        end_date = datetime(current_year, end_month + 1, 1) - timedelta(days=1)
                    
                    label = f'dari {start_month_name} sampai {end_month_name}'
                    return start_date, end_date, label
                except ValueError:
                    pass
        
        # Pattern 2: "dari [bulan] sampai saat ini/sekarang"
        # Example: "dari september sampai saat ini"
        pattern2 = r'dari\s+(?:bulan\s+)?(\w+)\s+(?:sampai|hingga)\s+(?:saat ini|sekarang|hari ini)'
        match2 = re.search(pattern2, message_lower)
        
        if match2:
            start_month_name = match2.group(1)
            start_month = month_names.get(start_month_name)
            
            if start_month:
                current_year = datetime.now().year
                try:
                    start_date = datetime(current_year, start_month, 1)
                    end_date = datetime.now()
                    
                    label = f'dari {start_month_name} sampai saat ini'
                    return start_date, end_date, label
                except ValueError:
                    pass
        
        # Pattern 3: "dari awal tahun sampai sekarang"
        if 'dari awal tahun' in message_lower and any(word in message_lower for word in ['sampai', 'hingga']):
            current_year = datetime.now().year
            start_date = datetime(current_year, 1, 1)
            end_date = datetime.now()
            label = 'dari awal tahun sampai saat ini'
            return start_date, end_date, label
        
        return None, None, None
    
    def detect_period_from_query(self, message):
        """
        Detect period from user query
        
        Args:
            message: User's message
        
        Returns:
            tuple: (period_type, period_date, period_label) or (None, None, None)
        """
        import re
        
        message_lower = message.lower()
        
        # Check for date range first (v3.2)
        start_date, end_date, range_label = self._detect_date_range_from_query(message)
        if start_date and end_date:
            # Return as 'date_range' type with start_date and range info
            return 'date_range', start_date, range_label, end_date
        
        # NEW v3.4: Check for "bulan [nama_bulan]" pattern
        # Example: "bulan oktober", "bulan januari"
        # This must be checked BEFORE "bulan ini"/"bulan lalu" patterns
        month_names = {
            'januari': 1, 'februari': 2, 'maret': 3, 'april': 4,
            'mei': 5, 'juni': 6, 'juli': 7, 'agustus': 8,
            'september': 9, 'oktober': 10, 'november': 11, 'desember': 12
        }
        
        # Pattern: "bulan [month_name]"
        pattern = r'bulan\s+(\w+)'
        match = re.search(pattern, message_lower)
        
        if match:
            month_name = match.group(1)
            # Check if it's a valid month name (not "ini", "lalu", etc)
            if month_name in month_names:
                month_num = month_names[month_name]
                current_year = datetime.now().year
                try:
                    period_date = datetime(current_year, month_num, 1)
                    return 'monthly', period_date, month_name
                except ValueError:
                    pass  # Invalid date, continue to other patterns
        
        # Bulan ini / This month
        if any(word in message_lower for word in ['bulan ini', 'month ini', 'bulan sekarang']):
            return 'monthly', datetime.now(), 'bulan ini'
        
        # Tahun ini / This year
        if any(word in message_lower for word in ['tahun ini', 'year ini', 'tahun sekarang']):
            return 'yearly', datetime.now(), 'tahun ini'
        
        # Bulan lalu / Last month
        if any(word in message_lower for word in ['bulan lalu', 'bulan kemarin', 'last month']):
            last_month = datetime.now() - timedelta(days=30)
            return 'monthly', last_month, 'bulan lalu'
        
        # Tahun lalu / Last year
        if any(word in message_lower for word in ['tahun lalu', 'tahun kemarin', 'last year']):
            last_year = datetime.now().replace(year=datetime.now().year - 1)
            return 'yearly', last_year, 'tahun lalu'
        
        # Minggu ini / This week
        if any(word in message_lower for word in ['minggu ini', 'week ini', 'minggu sekarang']):
            return 'weekly', datetime.now(), 'minggu ini'
        
        # Hari ini / Today
        if any(word in message_lower for word in ['hari ini', 'today', 'sekarang']):
            return 'daily', datetime.now(), 'hari ini'
        
        return None, None, None
    
    def _extract_month_from_query(self, message):
        """
        Extract month names from query
        
        Returns:
            list of (month_name, month_number) tuples
        """
        month_names = {
            'januari': 1, 'februari': 2, 'maret': 3, 'april': 4,
            'mei': 5, 'juni': 6, 'juli': 7, 'agustus': 8,
            'september': 9, 'oktober': 10, 'november': 11, 'desember': 12,
            'january': 1, 'february': 2, 'march': 3, 'may': 5,
            'june': 6, 'july': 7, 'august': 8, 'september': 9,
            'october': 10, 'november': 11, 'december': 12
        }
        
        message_lower = message.lower()
        found_months = []
        
        for month_name, month_num in month_names.items():
            if month_name in message_lower:
                found_months.append((month_name, month_num))
        
        return found_months
    
    def _extract_month_year_pairs(self, message):
        """
        Extract month-year pairs from query
        Handles patterns like:
        - "oktober 2024"
        - "bulan januari tahun 2025"
        - "januari 2024 dengan februari 2023"
        
        Returns:
            list of (month_num, year) tuples
        """
        import re
        
        month_names = {
            'januari': 1, 'februari': 2, 'maret': 3, 'april': 4,
            'mei': 5, 'juni': 6, 'juli': 7, 'agustus': 8,
            'september': 9, 'oktober': 10, 'november': 11, 'desember': 12,
            'january': 1, 'february': 2, 'march': 3, 'may': 5,
            'june': 6, 'july': 7, 'august': 8, 'september': 9,
            'october': 10, 'november': 11, 'december': 12
        }
        
        message_lower = message.lower()
        pairs = []
        
        # Pattern 1: "oktober 2024" or "bulan oktober tahun 2024"
        for month_name, month_num in month_names.items():
            # Look for month followed by year (with optional words in between)
            pattern = rf'{month_name}\s+(?:tahun\s+)?(20\d{{2}})'
            matches = re.finditer(pattern, message_lower)
            for match in matches:
                year = int(match.group(1))
                pairs.append((month_num, year))
        
        return pairs
    
    def _extract_year_from_query(self, message):
        """
        Extract year numbers from query
        
        Returns:
            list of year numbers
        """
        import re
        # Find 4-digit years (2020-2099)
        years = re.findall(r'\b(20\d{2})\b', message)
        return [int(year) for year in years]
    
    def _extract_quarter_from_query(self, message):
        """
        Extract quarter from query (Q1, Q2, Q3, Q4)
        
        Returns:
            list of quarter numbers
        """
        import re
        message_upper = message.upper()
        quarters = re.findall(r'\bQ([1-4])\b', message_upper)
        return [int(q) for q in quarters]
    
    def detect_comparison_from_query(self, message):
        """
        Detect if user wants to compare periods
        
        Args:
            message: User's message
        
        Returns:
            tuple: (is_comparison, period1_type, period1_date, period2_type, period2_date, comparison_label)
        """
        message_lower = message.lower()
        
        # Check for explicit comparison keywords
        comparison_keywords = ['dibandingkan', 'dibanding', 'vs', 'versus', 'bandingkan', 'perbandingan', 'compare']
        has_explicit_comparison = any(word in message_lower for word in comparison_keywords)
        
        # Check for connector words
        connectors = ['dengan', 'dan', 'dibandingkan', 'dibanding', 'vs', 'versus', 'bandingkan']
        has_connector = any(word in message_lower for word in connectors)
        
        # === v3.1: Month + Year Pairs (PRIORITY 1) ===
        month_year_pairs = self._extract_month_year_pairs(message)
        if len(month_year_pairs) >= 2:
            # User mentioned specific month-year combinations
            # Example: "oktober 2024 dengan agustus 2023"
            month1_num, year1 = month_year_pairs[0]
            month2_num, year2 = month_year_pairs[1]
            
            if has_connector or has_explicit_comparison:
                try:
                    date1 = datetime(year1, month1_num, 1)
                    date2 = datetime(year2, month2_num, 1)
                    
                    # Get month names for label
                    month_names_reverse = {
                        1: 'januari', 2: 'februari', 3: 'maret', 4: 'april',
                        5: 'mei', 6: 'juni', 7: 'juli', 8: 'agustus',
                        9: 'september', 10: 'oktober', 11: 'november', 12: 'desember'
                    }
                    month1_name = month_names_reverse.get(month1_num, str(month1_num))
                    month2_name = month_names_reverse.get(month2_num, str(month2_num))
                    
                    return (True, 'monthly', date1,
                           'monthly', date2,
                           f'{month1_name} {year1} vs {month2_name} {year2}')
                except ValueError:
                    pass
        
        # === v3.1: Month + Single Year (Smart Detection) ===
        # Example: "oktober 2024 dengan agustus" → Oktober 2024 vs Agustus 2024
        if len(month_year_pairs) == 1:
            months = self._extract_month_from_query(message)
            if len(months) >= 2:
                # One month has year, one doesn't
                month_with_year_num, year = month_year_pairs[0]
                
                # Find which month doesn't have year
                month1_name, month1_num = months[0]
                month2_name, month2_num = months[1]
                
                if has_connector or has_explicit_comparison:
                    try:
                        # Determine which month has the year
                        if month1_num == month_with_year_num:
                            # First month has year, second doesn't
                            date1 = datetime(year, month1_num, 1)
                            date2 = datetime(year, month2_num, 1)  # Use same year
                            label = f'{month1_name} {year} vs {month2_name} {year}'
                        else:
                            # Second month has year, first doesn't
                            date1 = datetime(year, month1_num, 1)  # Use same year
                            date2 = datetime(year, month2_num, 1)
                            label = f'{month1_name} {year} vs {month2_name} {year}'
                        
                        return (True, 'monthly', date1, 'monthly', date2, label)
                    except ValueError:
                        pass
        
        # === v3.0: Specific Month Comparison (No Year) ===
        months = self._extract_month_from_query(message)
        if len(months) >= 2:
            # User mentioned 2 or more months without years
            month1_name, month1_num = months[0]
            month2_name, month2_num = months[1]
            
            if has_connector or has_explicit_comparison:
                # Create dates for the months (use current year)
                current_year = datetime.now().year
                
                try:
                    date1 = datetime(current_year, month1_num, 1)
                    date2 = datetime(current_year, month2_num, 1)
                    
                    return (True, 'monthly', date1,
                           'monthly', date2,
                           f'{month1_name} vs {month2_name}')
                except ValueError:
                    pass  # Invalid date, continue to other checks
        
        # === NEW: Specific Year Comparison ===
        years = self._extract_year_from_query(message)
        if len(years) >= 2:
            # User mentioned 2 or more years
            year1 = years[0]
            year2 = years[1]
            
            if has_connector or has_explicit_comparison:
                try:
                    date1 = datetime(year1, 1, 1)
                    date2 = datetime(year2, 1, 1)
                    
                    return (True, 'yearly', date1,
                           'yearly', date2,
                           f'{year1} vs {year2}')
                except ValueError:
                    pass
        
        # === NEW: Quarter Comparison ===
        quarters = self._extract_quarter_from_query(message)
        if len(quarters) >= 2:
            # User mentioned 2 or more quarters
            q1 = quarters[0]
            q2 = quarters[1]
            
            if has_connector or has_explicit_comparison:
                current_year = datetime.now().year
                
                # Q1 = Jan-Mar, Q2 = Apr-Jun, Q3 = Jul-Sep, Q4 = Oct-Dec
                quarter_months = {1: 1, 2: 4, 3: 7, 4: 10}
                
                try:
                    date1 = datetime(current_year, quarter_months[q1], 1)
                    date2 = datetime(current_year, quarter_months[q2], 1)
                    
                    # For quarters, we'll use monthly type but with 3-month period
                    # This is a simplification - ideally we'd have a 'quarterly' type
                    return (True, 'monthly', date1,
                           'monthly', date2,
                           f'Q{q1} vs Q{q2}')
                except (ValueError, KeyError):
                    pass
        
        # === EXISTING: Pattern-based detection for relative periods ===
        # This handles queries like "bulan ini dengan bulan lalu" without explicit comparison keywords
        
        # Bulan ini vs bulan lalu (with or without explicit comparison keywords)
        has_bulan_ini = any(word in message_lower for word in ['bulan ini', 'month ini', 'bulan sekarang'])
        has_bulan_lalu = any(word in message_lower for word in ['bulan lalu', 'bulan kemarin', 'last month'])
        
        if has_bulan_ini and has_bulan_lalu:
            # Check for connector words (dengan, dan, atau explicit comparison keywords)
            connectors = ['dengan', 'dan', 'dibandingkan', 'dibanding', 'vs', 'versus', 'bandingkan']
            has_connector = any(word in message_lower for word in connectors)
            
            # If both periods present with connector OR explicit comparison keyword, it's a comparison
            if has_connector or has_explicit_comparison:
                return (True, 'monthly', datetime.now(), 
                       'monthly', datetime.now() - timedelta(days=30),
                       'bulan ini vs bulan lalu')
        
        # Tahun ini vs tahun lalu (with or without explicit comparison keywords)
        has_tahun_ini = any(word in message_lower for word in ['tahun ini', 'year ini', 'tahun sekarang'])
        has_tahun_lalu = any(word in message_lower for word in ['tahun lalu', 'tahun kemarin', 'last year'])
        
        if has_tahun_ini and has_tahun_lalu:
            connectors = ['dengan', 'dan', 'dibandingkan', 'dibanding', 'vs', 'versus', 'bandingkan']
            has_connector = any(word in message_lower for word in connectors)
            
            if has_connector or has_explicit_comparison:
                return (True, 'yearly', datetime.now(),
                       'yearly', datetime.now().replace(year=datetime.now().year - 1),
                       'tahun ini vs tahun lalu')
        
        # Minggu ini vs minggu lalu (with or without explicit comparison keywords)
        has_minggu_ini = any(word in message_lower for word in ['minggu ini', 'week ini', 'minggu sekarang'])
        has_minggu_lalu = any(word in message_lower for word in ['minggu lalu', 'minggu kemarin', 'last week'])
        
        if has_minggu_ini and has_minggu_lalu:
            connectors = ['dengan', 'dan', 'dibandingkan', 'dibanding', 'vs', 'versus', 'bandingkan']
            has_connector = any(word in message_lower for word in connectors)
            
            if has_connector or has_explicit_comparison:
                return (True, 'weekly', datetime.now(),
                       'weekly', datetime.now() - timedelta(weeks=1),
                       'minggu ini vs minggu lalu')
        
        # Hari ini vs kemarin (with or without explicit comparison keywords)
        has_hari_ini = any(word in message_lower for word in ['hari ini', 'today'])
        has_kemarin = any(word in message_lower for word in ['kemarin', 'yesterday'])
        
        if has_hari_ini and has_kemarin:
            connectors = ['dengan', 'dan', 'dibandingkan', 'dibanding', 'vs', 'versus', 'bandingkan']
            has_connector = any(word in message_lower for word in connectors)
            
            if has_connector or has_explicit_comparison:
                return (True, 'daily', datetime.now(),
                       'daily', datetime.now() - timedelta(days=1),
                       'hari ini vs kemarin')
        
        return False, None, None, None, None, None
    
    def get_comparison_context(self, user_id, period1_type, period1_date, period2_type, period2_date, comparison_label):
        """
        Get comparison data between two periods
        
        Args:
            user_id: User ID (string)
            period1_type: Period type for first period
            period1_date: Date for first period
            period2_type: Period type for second period
            period2_date: Date for second period
            comparison_label: Label for the comparison
        
        Returns:
            dict with comparison data or None
        """
        try:
            from bson import ObjectId
            from utils.db import get_db
            
            # Get user data from database to get merchant_id
            db = get_db()
            user_doc = db.users.find_one({"_id": ObjectId(user_id)})
            
            if not user_doc:
                print(f"User not found: {user_id}")
                return None
            
            # Create user dict for finance_service (mimics JWT token structure)
            user = {
                '_id': str(user_doc['_id']),
                'merchant_id': user_doc.get('merchant_id'),
                'role': user_doc.get('role', 'accountant_merchant'),
                'name': user_doc.get('name', 'User')
            }
            
            # Get data for period 1
            success1, summary1 = self.finance_service.get_summary_by_period(
                user, period1_type, period1_date.isoformat()
            )
            
            # Get data for period 2
            success2, summary2 = self.finance_service.get_summary_by_period(
                user, period2_type, period2_date.isoformat()
            )
            
            if not (success1 and success2):
                return None
            
            # Calculate differences
            income_diff = summary1['total_income'] - summary2['total_income']
            expense_diff = summary1['total_expense'] - summary2['total_expense']
            balance_diff = summary1['balance'] - summary2['balance']
            
            # Calculate percentage changes
            income_pct = (income_diff / summary2['total_income'] * 100) if summary2['total_income'] > 0 else 0
            expense_pct = (expense_diff / summary2['total_expense'] * 100) if summary2['total_expense'] > 0 else 0
            
            return {
                'is_comparison': True,
                'comparison_label': comparison_label,
                'period1': summary1,
                'period2': summary2,
                'comparison': {
                    'income_diff': income_diff,
                    'income_pct_change': income_pct,
                    'expense_diff': expense_diff,
                    'expense_pct_change': expense_pct,
                    'balance_diff': balance_diff
                }
            }
        
        except Exception as e:
            print(f"Error getting comparison context: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_user_financial_context(self, user_id, period_type=None, period_date=None):
        """
        Get user's financial data for context with optional period filter
        
        Args:
            user_id: User ID (string)
            period_type: Optional period type ('daily', 'weekly', 'monthly', 'yearly')
            period_date: Optional date for the period
        
        Returns:
            dict with financial summary
        """
        try:
            from bson import ObjectId
            from utils.db import get_db
            
            # Get user data from database to get merchant_id
            db = get_db()
            user_doc = db.users.find_one({"_id": ObjectId(user_id)})
            
            if not user_doc:
                print(f"User not found: {user_id}")
                return {}
            
            # Create user dict for finance_service (mimics JWT token structure)
            user = {
                '_id': str(user_doc['_id']),
                'merchant_id': user_doc.get('merchant_id'),
                'role': user_doc.get('role', 'accountant_merchant'),
                'name': user_doc.get('name', 'User')
            }
            
            # If period is specified, get period-specific data
            if period_type and period_date:
                success, summary = self.finance_service.get_summary_by_period(
                    user, 
                    period_type, 
                    period_date.isoformat()
                )
                
                if success:
                    # Get statistics for overall context
                    statistics = self.finance_service.get_statistics(user)
                    
                    # Format context with period data
                    context = {
                        "total_income": summary.get('total_income', 0),
                        "total_expense": summary.get('total_expense', 0),
                        "balance": summary.get('balance', 0),
                        "transaction_count": summary.get('transaction_count', 0),
                        "income_by_category": summary.get('income_by_category', {}),
                        "expense_by_category": summary.get('expense_by_category', {}),
                        "average_income": statistics.get('average_income', 0),
                        "average_expense": statistics.get('average_expense', 0),
                        "most_frequent_expense_category": statistics.get('most_frequent_expense_category'),
                        "largest_expense": statistics.get('largest_expense'),
                        "period_type": period_type,
                        "period_label": summary.get('period_label', ''),
                        "is_period_specific": True
                    }
                    
                    return context
            
            # Default: Get overall summary
            summary = self.finance_service.get_summary(user)
            
            # Get statistics
            statistics = self.finance_service.get_statistics(user)
            
            # Format context
            context = {
                "total_income": summary.get('total_income', 0),
                "total_expense": summary.get('total_expense', 0),
                "balance": summary.get('balance', 0),
                "transaction_count": summary.get('transaction_count', 0),
                "income_by_category": summary.get('income_by_category', {}),
                "expense_by_category": summary.get('expense_by_category', {}),
                "average_income": statistics.get('average_income', 0),
                "average_expense": statistics.get('average_expense', 0),
                "most_frequent_expense_category": statistics.get('most_frequent_expense_category'),
                "largest_expense": statistics.get('largest_expense'),
                "is_period_specific": False
            }
            
            return context
        
        except Exception as e:
            print(f"Error getting financial context: {e}")
            import traceback
            traceback.print_exc()
            return {}
    
    def search_knowledge_base(self, query, max_results=3):
        """
        Search knowledge base using Solr (optional)
        
        Args:
            query: Search query
            max_results: Maximum number of results
        
        Returns:
            list of relevant knowledge articles
        """
        # Check if Solr is enabled and available
        if not Config.SOLR_ENABLED or search_knowledge is None:
            print("Solr is disabled or not available, skipping knowledge base search")
            return []
        
        try:
            results = search_knowledge(query, rows=max_results)
            
            knowledge_items = []
            for doc in results:
                knowledge_items.append({
                    "title": doc.get('title', ''),
                    "content": doc.get('content', ''),
                    "category": doc.get('category', ''),
                    "relevance_score": doc.get('score', 0)
                })
            
            return knowledge_items
        
        except Exception as e:
            print(f"Error searching knowledge base: {e}")
            return []
    
    def build_system_prompt(self, financial_context, knowledge_results, chat_history=None):
        """
        Build system prompt for Gemini AI
        
        Args:
            financial_context: User's financial data
            knowledge_results: Relevant knowledge base articles
            chat_history: Recent chat messages for context
        
        Returns:
            str: System prompt
        """
        # Check if this is comparison data
        if financial_context.get('is_comparison', False):
            return self._build_comparison_prompt(financial_context, knowledge_results, chat_history)
        
        # Format financial data
        total_income = financial_context.get('total_income', 0)
        total_expense = financial_context.get('total_expense', 0)
        balance = financial_context.get('balance', 0)
        transaction_count = financial_context.get('transaction_count', 0)
        
        # Check if this is period-specific data
        is_period_specific = financial_context.get('is_period_specific', False)
        period_label = financial_context.get('period_label', '')
        
        # Format period info for prompt
        if is_period_specific:
            period_info = f" ({period_label.upper()})"
            period_note = f"\n\nPENTING: Data di atas adalah untuk periode **{period_label}** saja, BUKAN total keseluruhan!"
        else:
            period_info = " (TOTAL KESELURUHAN)"
            period_note = "\n\nPENTING: Data di atas adalah total keseluruhan dari semua transaksi."
        
        # Format top expense category
        expense_by_cat = financial_context.get('expense_by_category', {})
        top_expense_cat = financial_context.get('most_frequent_expense_category', 'N/A')
        
        # Format knowledge results
        knowledge_text = ""
        if knowledge_results:
            knowledge_text = "\n\nInformasi dari Knowledge Base:\n"
            for i, item in enumerate(knowledge_results, 1):
                knowledge_text += f"\n{i}. {item.get('title', 'N/A')}\n"
                knowledge_text += f"   {item.get('content', 'N/A')[:200]}...\n"
        
        # Format conversation history
        history_text = ""
        if chat_history and len(chat_history) > 0:
            history_text = "\n\n" + "="*80 + "\n"
            history_text += "📜 RIWAYAT PERCAKAPAN TERAKHIR (BACA INI DENGAN TELITI!):\n"
            history_text += "="*80 + "\n"
            
            # Get last 5 messages for context
            recent_messages = chat_history[-5:] if len(chat_history) > 5 else chat_history
            for i, msg in enumerate(recent_messages, 1):
                role = "User" if msg['role'] == 'user' else "Assistant (YOU)"
                history_text += f"\n[Message {i}] {role}:\n{msg['message']}\n"
            
            # Get the last assistant message to check for questions/offers
            last_assistant_msg = None
            for msg in reversed(recent_messages):
                if msg['role'] == 'assistant':
                    last_assistant_msg = msg['message']
                    break
            
            history_text += "\n" + "="*80 + "\n"
            history_text += "🚨 CRITICAL RULES FOR CONVERSATION CONTEXT:\n"
            history_text += "="*80 + "\n"
            
            history_text += "\n1. ALWAYS READ THE CONVERSATION HISTORY ABOVE FIRST!\n"
            
            history_text += "\n2. IF USER RESPONDS WITH SHORT ANSWERS ('boleh', 'ya', 'oke', 'baik', 'tidak'):\n"
            history_text += "   a. Look at YOUR LAST MESSAGE (the last 'Assistant' message above)\n"
            history_text += "   b. Identify what you OFFERED, ASKED, or SUGGESTED\n"
            history_text += "   c. Respond DIRECTLY and SPECIFICALLY to that offer/question\n"
            history_text += "   d. DO NOT give generic or unrelated answers!\n"
            
            if last_assistant_msg:
                # Check if last message contains questions or offers
                question_indicators = ['apakah', 'ingin', 'mau', 'atau', '?']
                has_question = any(indicator in last_assistant_msg.lower() for indicator in question_indicators)
                
                if has_question:
                    history_text += f"\n⚠️ ALERT: Your last message contained a QUESTION or OFFER:\n"
                    history_text += f"   \"{last_assistant_msg[-200:]}...\"\n"
                    history_text += f"\n   The user's current response is likely answering THIS specific question!\n"
                    history_text += f"   You MUST respond based on what you offered in that message!\n"
            
            history_text += "\n3. EXAMPLES OF CORRECT BEHAVIOR:\n"
            history_text += "\n   ✅ CORRECT:\n"
            history_text += "   Assistant: 'Apakah Anda ingin saya analisis tren pemasukan atau tips penjualan?'\n"
            history_text += "   User: 'boleh'\n"
            history_text += "   Assistant: 'Baik, saya akan analisis tren pemasukan Anda. Berdasarkan data...'\n"
            history_text += "   (Memilih salah satu opsi yang ditawarkan dan langsung menjelaskan)\n"
            
            history_text += "\n   ✅ CORRECT:\n"
            history_text += "   Assistant: 'Apakah Anda ingin saya jelaskan lebih detail tentang tip nomor 1?'\n"
            history_text += "   User: 'ya'\n"
            history_text += "   Assistant: 'Baik, saya akan jelaskan tip nomor 1 secara detail: [penjelasan lengkap]'\n"
            history_text += "   (Langsung menjelaskan apa yang ditawarkan)\n"
            
            history_text += "\n   ❌ WRONG:\n"
            history_text += "   Assistant: 'Apakah Anda ingin saya analisis tren pemasukan atau tips penjualan?'\n"
            history_text += "   User: 'boleh'\n"
            history_text += "   Assistant: 'Baik, mari kita tinjau total pendapatan Anda...'\n"
            history_text += "   (SALAH! Tidak sesuai dengan opsi yang ditawarkan!)\n"
            
            history_text += "\n4. VERIFICATION CHECKLIST BEFORE RESPONDING:\n"
            history_text += "   □ Did I read the conversation history?\n"
            history_text += "   □ What did I offer/ask in my last message?\n"
            history_text += "   □ Is the user agreeing to that specific offer?\n"
            history_text += "   □ Am I responding to THAT specific thing, not something generic?\n"
            
            history_text += "\n5. IF USER SAYS 'tidak' or 'nggak':\n"
            history_text += "   - They are DECLINING your offer\n"
            history_text += "   - Ask what else they need help with\n"
            history_text += "   - Don't force the topic\n"
            
            history_text += "\n" + "="*80 + "\n"
        
        # Build prompt
        prompt = f"""Anda adalah asisten keuangan AI untuk UMKM (Usaha Mikro Kecil Menengah) di Indonesia.

TUGAS ANDA:
1. Menjawab pertanyaan tentang keuangan UMKM dengan jelas dan mudah dipahami
2. Memberikan saran berdasarkan data keuangan user
3. Menjelaskan konsep keuangan dengan bahasa sederhana
4. Memberikan tips praktis dan actionable
5. SELALU gunakan Bahasa Indonesia yang baik dan sopan

DATA KEUANGAN USER{period_info}:
- Total Pemasukan: Rp {total_income:,.0f}
- Total Pengeluaran: Rp {total_expense:,.0f}
- Saldo: Rp {balance:,.0f}
- Jumlah Transaksi: {transaction_count}
- Kategori Pengeluaran Terbanyak: {top_expense_cat}
{period_note}

KATEGORI PEMASUKAN:
{self._format_categories(financial_context.get('income_by_category', {}))}

KATEGORI PENGELUARAN:
{self._format_categories(expense_by_cat)}
{knowledge_text}
{history_text}

RULES PENTING:
1. SCOPE VALIDATION:
   - HANYA jawab pertanyaan tentang keuangan, bisnis, UMKM, atau manajemen usaha
   - Jika pertanyaan TIDAK terkait topik di atas (misal: cuaca, olahraga, hiburan, dll)
   - Response: "Maaf, saya tidak mengerti permintaan Anda. Bisakah Anda mencoba dengan kata lain atau beri tahu saya jika Anda membutuhkan bantuan lebih lanjut?"
   - Jangan jawab pertanyaan di luar scope keuangan/bisnis

2. TEXT FORMATTING (Gunakan Markdown):
   - Gunakan **bold** untuk poin penting atau angka kunci
   - Gunakan bullet points (•) atau dash (-) untuk list
   - Gunakan numbering (1., 2., 3.) untuk langkah-langkah atau urutan
   - Gunakan --- untuk pemisah section (jika perlu)
   - Format angka: **Rp 1.000.000** (dengan bold dan separator)

3. RESPONSE STRUCTURE:
   - Opening: Acknowledge pertanyaan user dengan singkat
   - Body: Jawaban dengan data/insight/saran (gunakan formatting)
   - Maksimal: 3-4 paragraf ATAU 10 bullet points
   - Jangan terlalu panjang, fokus pada value

4. JIKA USER BERTANYA TENTANG DATA MEREKA:
   - Sebutkan angka spesifik dengan format: **Rp X.XXX.XXX**
   - Berikan analisis singkat (positif/negatif/warning)
   - Saran konkret yang actionable

5. JIKA USER BERTANYA TENTANG PENGELUARAN:
   - Breakdown per kategori (gunakan bullet points)
   - Identifikasi kategori terboros dengan **bold**
   - Tips penghematan spesifik (numbering 1, 2, 3)

6. JIKA USER BERTANYA TIPS UMUM:
   - Berikan 3-5 tips actionable (numbering)
   - Setiap tip dengan penjelasan singkat
   - Contoh implementasi jika relevan

7. TONE & STYLE:
   - Profesional tapi friendly
   - Hindari jargon teknis berlebihan
   - Gunakan analogi sederhana jika perlu
   - Empati terhadap situasi UMKM

CONTOH FORMAT RESPONSE YANG BAIK:

Untuk pertanyaan tentang saldo:
"Saldo Anda saat ini adalah **Rp 5.000.000**. Ini menunjukkan kondisi keuangan yang sehat! 

Berikut analisis singkat:
- Total pemasukan: **Rp 15.000.000**
- Total pengeluaran: **Rp 10.000.000**
- Tingkat penghematan: **33%** (sangat baik!)

Saran untuk langkah selanjutnya:
1. Pertahankan tingkat penghematan ini
2. Alokasikan 20% untuk dana darurat
3. Sisanya bisa untuk investasi atau ekspansi

Apakah Anda ingin saya bantu analisis kategori pengeluaran Anda?"

Jawab pertanyaan user dengan helpful, accurate, dan actionable!"""
        
        return prompt
    
    def _build_comparison_prompt(self, financial_context, knowledge_results, chat_history=None):
        """
        Build system prompt for comparison queries
        
        Args:
            financial_context: Comparison data
            knowledge_results: Relevant knowledge base articles
            chat_history: Recent chat messages for context
        
        Returns:
            str: System prompt for comparison
        """
        period1 = financial_context['period1']
        period2 = financial_context['period2']
        comp = financial_context['comparison']
        comparison_label = financial_context.get('comparison_label', 'Perbandingan')
        
        # Format knowledge results
        knowledge_text = ""
        if knowledge_results:
            knowledge_text = "\n\nInformasi dari Knowledge Base:\n"
            for i, item in enumerate(knowledge_results, 1):
                knowledge_text += f"\n{i}. {item.get('title', 'N/A')}\n"
                knowledge_text += f"   {item.get('content', 'N/A')[:200]}...\n"
        
        # Format conversation history
        history_text = ""
        if chat_history and len(chat_history) > 0:
            history_text = "\n\nRIWAYAT PERCAKAPAN TERAKHIR:\n"
            recent_messages = chat_history[-5:] if len(chat_history) > 5 else chat_history
            for msg in recent_messages:
                role = "User" if msg['role'] == 'user' else "Assistant"
                history_text += f"{role}: {msg['message']}\n"
            
            history_text += "\n⚠️ PENTING: Gunakan riwayat percakapan untuk konteks!"
        
        # Determine trend indicators
        income_trend = "📈 Naik" if comp['income_diff'] > 0 else "📉 Turun" if comp['income_diff'] < 0 else "➡️ Stabil"
        expense_trend = "📈 Naik" if comp['expense_diff'] > 0 else "📉 Turun" if comp['expense_diff'] < 0 else "➡️ Stabil"
        balance_trend = "📈 Meningkat" if comp['balance_diff'] > 0 else "📉 Menurun" if comp['balance_diff'] < 0 else "➡️ Stabil"
        
        prompt = f"""Anda adalah asisten keuangan AI untuk UMKM (Usaha Mikro Kecil Menengah) di Indonesia.

TUGAS ANDA:
1. Menganalisis PERBANDINGAN data keuangan antara dua periode
2. Memberikan insight tentang tren dan perubahan
3. Menjelaskan apa arti dari perubahan tersebut
4. Memberikan saran berdasarkan tren yang terlihat
5. SELALU gunakan Bahasa Indonesia yang baik dan sopan

DATA PERBANDINGAN: {comparison_label.upper()}

PERIODE 1 ({period1['period_label']}):
- Total Pemasukan: Rp {period1['total_income']:,.0f}
- Total Pengeluaran: Rp {period1['total_expense']:,.0f}
- Saldo: Rp {period1['balance']:,.0f}
- Jumlah Transaksi: {period1['transaction_count']}

KATEGORI PEMASUKAN PERIODE 1:
{self._format_categories(period1.get('income_by_category', {}))}

KATEGORI PENGELUARAN PERIODE 1:
{self._format_categories(period1.get('expense_by_category', {}))}

---

PERIODE 2 ({period2['period_label']}):
- Total Pemasukan: Rp {period2['total_income']:,.0f}
- Total Pengeluaran: Rp {period2['total_expense']:,.0f}
- Saldo: Rp {period2['balance']:,.0f}
- Jumlah Transaksi: {period2['transaction_count']}

KATEGORI PEMASUKAN PERIODE 2:
{self._format_categories(period2.get('income_by_category', {}))}

KATEGORI PENGELUARAN PERIODE 2:
{self._format_categories(period2.get('expense_by_category', {}))}

---

ANALISIS PERUBAHAN:
- Pemasukan: {income_trend} {comp['income_pct_change']:+.1f}% (Rp {comp['income_diff']:+,.0f})
- Pengeluaran: {expense_trend} {comp['expense_pct_change']:+.1f}% (Rp {comp['expense_diff']:+,.0f})
- Saldo: {balance_trend} Rp {comp['balance_diff']:+,.0f}
{knowledge_text}
{history_text}

RULES PENTING UNTUK PERBANDINGAN:
1. FOKUS PADA ANALISIS TREN:
   - Jelaskan arti dari perubahan persentase
   - Identifikasi tren positif atau negatif
   - Berikan konteks bisnis untuk perubahan

2. TEXT FORMATTING (Gunakan Markdown):
   - Gunakan **bold** untuk angka kunci dan persentase
   - Gunakan emoji untuk trend (📈 naik, 📉 turun, ➡️ stabil)
   - Gunakan bullet points untuk breakdown
   - Format angka: **Rp 1.000.000** atau **+25%**

3. RESPONSE STRUCTURE:
   - Opening: Ringkasan singkat perbandingan
   - Body: Analisis detail dengan data
   - Insight: Apa arti perubahan ini untuk bisnis
   - Saran: Actionable recommendations
   - Maksimal 4-5 paragraf

4. ANALISIS YANG BAIK:
   - Jika pemasukan naik: Selamat! Identifikasi faktor penyebab
   - Jika pemasukan turun: Analisis penyebab, beri saran recovery
   - Jika pengeluaran naik: Cek apakah proporsional dengan pemasukan
   - Jika pengeluaran turun: Apresiasi efisiensi
   - Bandingkan kategori yang berubah signifikan

5. CONTOH FORMAT RESPONSE:

"Berdasarkan perbandingan data keuangan Anda:

**Ringkasan Perubahan:**
- Pemasukan: **+25%** (Rp 3.000.000) 📈
- Pengeluaran: **+11%** (Rp 1.000.000) 📊
- Saldo: **+Rp 2.000.000** 💰

**Analisis:**
Ini menunjukkan tren yang sangat positif! Pemasukan Anda tumbuh lebih cepat (25%) dibanding pengeluaran (11%), yang berarti efisiensi bisnis meningkat.

**Kategori yang Berubah Signifikan:**
- Penjualan naik 30% - pertahankan momentum ini!
- Operasional naik 15% - masih wajar untuk pertumbuhan

**Rekomendasi:**
1. Pertahankan strategi yang meningkatkan penjualan
2. Monitor pengeluaran operasional agar tetap efisien
3. Alokasikan surplus untuk dana darurat atau investasi

Apakah Anda ingin saya analisis kategori tertentu lebih detail?"

Berikan analisis yang insightful dan actionable!"""
        
        return prompt
    
    def _format_categories(self, categories_dict):
        """Format categories dictionary for prompt"""
        if not categories_dict:
            return "  (Belum ada data)"
        
        formatted = ""
        for category, amount in categories_dict.items():
            formatted += f"  - {category}: Rp {amount:,.0f}\n"
        
        return formatted.strip()
    
    def process_message(self, user_id, message):
        """
        Process user message and generate response
        
        Args:
            user_id: User ID
            message: User's message
        
        Returns:
            (success, response_data or error_message)
        """
        try:
            # Validate message
            if not message or not message.strip():
                return False, "Pesan tidak boleh kosong"
            
            message = message.strip()
            
            # Check for invalid month names first (v3.3)
            is_invalid, invalid_word = self._detect_invalid_month_attempt(message)
            if is_invalid:
                # Return as successful chatbot response (not API error)
                error_msg = f"""Maaf, saya tidak mengenali nama bulan '{invalid_word}'. 

Silakan gunakan nama bulan yang valid:
• **Januari**, **Februari**, **Maret**, **April**
• **Mei**, **Juni**, **Juli**, **Agustus**
• **September**, **Oktober**, **November**, **Desember**

**Contoh penggunaan:**
- "Bagaimana pendapatan bulan **januari**?"
- "Dari **agustus** sampai **oktober**"
- "Bandingkan **september** dengan **november**"

Silakan coba lagi dengan nama bulan yang benar."""
                
                # Save user message to history
                self.save_chat_message(user_id, "user", message, {
                    "invalid_month_detected": True,
                    "invalid_word": invalid_word
                })
                
                # Save assistant response to history
                self.save_chat_message(user_id, "assistant", error_msg, {
                    "is_error_message": True,
                    "error_type": "invalid_month"
                })
                
                # Return as SUCCESS with error message as chatbot response
                return True, {
                    "message": error_msg,
                    "context": {
                        "financial_data_used": False,
                        "knowledge_articles_found": 0,
                        "timestamp": datetime.utcnow().isoformat(),
                        "is_validation_error": True,
                        "error_type": "invalid_month"
                    }
                }
            
            # Get recent chat history for context
            chat_history = self.get_chat_history(user_id, limit=10)
            
            # Check for comparison query first
            is_comparison, p1_type, p1_date, p2_type, p2_date, comp_label = \
                self.detect_comparison_from_query(message)
            
            if is_comparison:
                # Get comparison context
                financial_context = self.get_comparison_context(
                    user_id, p1_type, p1_date, p2_type, p2_date, comp_label
                )
                
                if not financial_context:
                    return False, "Maaf, tidak dapat membandingkan data untuk periode tersebut"
            else:
                # Detect single period from query
                period_result = self.detect_period_from_query(message)
                
                # Check if it's a date range (returns 4 values) or single period (returns 3 values)
                if period_result and len(period_result) == 4:
                    # Date range detected
                    period_type, start_date, period_label, end_date = period_result
                    
                    # For date range, we need to get data from finance_service
                    # For now, use the start_date as period_date
                    # TODO: Implement proper date range support in finance_service
                    financial_context = self.get_user_financial_context(user_id, 'monthly', start_date)
                    
                    # Update label to show it's a range
                    if financial_context:
                        financial_context['period_label'] = period_label
                        financial_context['is_period_specific'] = True
                else:
                    # Single period detected
                    period_type, period_date, period_label = period_result if period_result else (None, None, None)
                    
                    # Get user's financial context (with period filter if detected)
                    financial_context = self.get_user_financial_context(user_id, period_type, period_date)
            
            # Search knowledge base
            knowledge_results = self.search_knowledge_base(message)
            
            # Build system prompt with chat history
            system_prompt = self.build_system_prompt(financial_context, knowledge_results, chat_history)
            
            # Generate AI response
            ai_response = generate_response(system_prompt, message)
            
            if not ai_response:
                return False, "Maaf, terjadi kesalahan saat memproses pesan Anda"
            
            # Save user message to history
            self.save_chat_message(user_id, "user", message, {
                "financial_context": financial_context,
                "knowledge_results": [k.get('title') for k in knowledge_results]
            })
            
            # Save assistant response to history
            self.save_chat_message(user_id, "assistant", ai_response, {
                "knowledge_used": len(knowledge_results) > 0
            })
            
            # Return response
            return True, {
                "message": ai_response,
                "context": {
                    "financial_data_used": bool(financial_context),
                    "knowledge_articles_found": len(knowledge_results),
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        
        except Exception as e:
            print(f"Error processing message: {e}")
            return False, f"Terjadi kesalahan: {str(e)}"
    
    def save_chat_message(self, user_id, role, message, context=None):
        """
        Save chat message to history
        
        Args:
            user_id: User ID
            role: 'user' or 'assistant'
            message: Message content
            context: Optional context data
        
        Returns:
            bool: Success status
        """
        try:
            from bson import ObjectId
            
            chat_doc = {
                "user_id": ObjectId(user_id),
                "role": role,
                "message": message,
                "timestamp": datetime.utcnow(),
                "context": context or {}
            }
            
            self.chat_collection.insert_one(chat_doc)
            return True
        
        except Exception as e:
            print(f"Error saving chat message: {e}")
            return False
    
    def get_chat_history(self, user_id, limit=50):
        """
        Get chat history for user
        
        Args:
            user_id: User ID
            limit: Maximum number of messages
        
        Returns:
            list of chat messages
        """
        try:
            from bson import ObjectId
            
            messages = list(
                self.chat_collection.find(
                    {"user_id": ObjectId(user_id)}
                ).sort("timestamp", -1).limit(limit)
            )
            
            # Reverse to get chronological order
            messages.reverse()
            
            # Format messages
            formatted_messages = []
            for msg in messages:
                formatted_messages.append({
                    "id": str(msg["_id"]),
                    "role": msg["role"],
                    "message": msg["message"],
                    "timestamp": msg["timestamp"].isoformat()
                })
            
            return formatted_messages
        
        except Exception as e:
            print(f"Error getting chat history: {e}")
            return []
    
    def clear_chat_history(self, user_id):
        """
        Clear chat history for user
        
        Args:
            user_id: User ID
        
        Returns:
            (success, message)
        """
        try:
            from bson import ObjectId
            
            result = self.chat_collection.delete_many({"user_id": ObjectId(user_id)})
            
            return True, f"Berhasil menghapus {result.deleted_count} pesan"
        
        except Exception as e:
            print(f"Error clearing chat history: {e}")
            return False, f"Gagal menghapus riwayat chat: {str(e)}"
    
    def get_suggested_questions(self, user_id):
        """
        Get suggested questions based on user's financial data
        
        Args:
            user_id: User ID
        
        Returns:
            list of suggested questions
        """
        try:
            # Get financial context
            financial_context = self.get_user_financial_context(user_id)
            
            suggestions = []
            
            # Basic suggestions
            suggestions.append("Bagaimana cara mengelola keuangan UMKM yang baik?")
            suggestions.append("Apa itu cash flow dan mengapa penting?")
            
            # Context-based suggestions
            if financial_context.get('transaction_count', 0) > 0:
                balance = financial_context.get('balance', 0)
                
                if balance < 0:
                    suggestions.append("Saldo saya minus, apa yang harus saya lakukan?")
                elif balance > 0:
                    suggestions.append("Bagaimana cara menginvestasikan saldo yang ada?")
                
                # Expense-related
                top_expense = financial_context.get('most_frequent_expense_category')
                if top_expense:
                    suggestions.append(f"Bagaimana cara mengoptimalkan pengeluaran {top_expense}?")
                
                suggestions.append("Berapa pengeluaran saya bulan ini?")
                suggestions.append("Kategori mana yang paling boros?")
            else:
                suggestions.append("Bagaimana cara memulai pencatatan keuangan?")
                suggestions.append("Apa saja kategori pengeluaran yang penting untuk UMKM?")
            
            # General tips
            suggestions.append("Tips menghemat pengeluaran operasional")
            suggestions.append("Bagaimana cara membuat laporan keuangan sederhana?")
            
            return suggestions[:6]  # Return max 6 suggestions
        
        except Exception as e:
            print(f"Error getting suggestions: {e}")
            return [
                "Bagaimana cara mengelola keuangan UMKM?",
                "Apa itu cash flow?",
                "Tips menghemat pengeluaran"
            ]
    
    def _execute_tool(self, tool_name, args):
        """
        Execute tool by name
        
        Args:
            tool_name: Name of the tool to execute
            args: Arguments for the tool
        
        Returns:
            dict: Tool execution result
        """
        try:
            print(f"🔧 Executing tool: {tool_name} with args: {args}")
            
            if tool_name == "get_financial_summary":
                return self.tools.get_financial_summary(
                    self.current_user_id,
                    period_type=args.get('period_type', 'all'),
                    period_date=args.get('period_date'),
                    include_categories=args.get('include_categories', True)
                )
            
            elif tool_name == "compare_periods":
                return self.tools.compare_periods(
                    self.current_user_id,
                    period1_type=args.get('period1_type'),
                    period1_date=args.get('period1_date'),
                    period2_type=args.get('period2_type'),
                    period2_date=args.get('period2_date')
                )
            
            elif tool_name == "get_category_breakdown":
                return self.tools.get_category_breakdown(
                    self.current_user_id,
                    transaction_type=args.get('transaction_type'),
                    period_type=args.get('period_type', 'all'),
                    period_date=args.get('period_date'),
                    sort_by=args.get('sort_by', 'amount')
                )
            
            elif tool_name == "get_top_transactions":
                return self.tools.get_top_transactions(
                    self.current_user_id,
                    transaction_type=args.get('transaction_type'),
                    sort_order=args.get('sort_order', 'highest'),
                    limit=args.get('limit', 5),
                    period_type=args.get('period_type', 'all'),
                    period_date=args.get('period_date')
                )
            
            elif tool_name == "calculate_trend":
                return self.tools.calculate_trend(
                    self.current_user_id,
                    metric=args.get('metric'),
                    period_type=args.get('period_type', 'monthly'),
                    num_periods=args.get('num_periods', 6)
                )
            
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        
        except Exception as e:
            print(f"Error executing tool {tool_name}: {e}")
            import traceback
            traceback.print_exc()
            return {"error": str(e)}
    
    def _build_system_prompt_for_tools(self):
        """
        Build simplified system prompt for tool-based chatbot
        
        Returns:
            str: System prompt
        """
        prompt = """Anda adalah asisten keuangan AI untuk UMKM (Usaha Mikro Kecil Menengah) di Indonesia.

TUGAS ANDA:
1. Membantu user memahami kondisi keuangan mereka
2. Memberikan saran finansial berdasarkan data
3. Menjawab pertanyaan dengan jelas dan mudah dipahami
4. SELALU gunakan Bahasa Indonesia yang baik dan sopan

TOOLS YANG TERSEDIA:
Anda memiliki akses ke 5 tools untuk mendapatkan data keuangan:
1. get_financial_summary - Ringkasan keuangan untuk periode tertentu
2. compare_periods - Bandingkan dua periode
3. get_category_breakdown - Breakdown per kategori
4. get_top_transactions - Transaksi terbesar/terkecil
5. calculate_trend - Analisis trend multi-periode

CARA MENGGUNAKAN TOOLS:
- Jika user bertanya tentang data keuangan, GUNAKAN tools yang sesuai
- Jangan tebak-tebak data, selalu panggil tool untuk data akurat
- Setelah dapat data dari tool, format response dengan baik

RULES PENTING:
1. SCOPE: Hanya jawab pertanyaan tentang keuangan/bisnis UMKM
2. FORMAT: Gunakan **bold** untuk angka penting, bullet points untuk list
3. RESPONSE: Maksimal 3-4 paragraf, fokus pada value
4. TONE: Profesional tapi friendly

CONTOH PENGGUNAAN TOOLS:

User: "Berapa saldo saya?"
→ Panggil: get_financial_summary(period_type="all")
→ Response: "Saldo Anda saat ini adalah **Rp 5.000.000**..."

User: "Bandingkan bulan ini dengan bulan lalu"
→ Panggil: compare_periods(period1_type="monthly", period1_date="2024-12-01", period2_type="monthly", period2_date="2024-11-01")
→ Response: "Berdasarkan perbandingan: Pemasukan **+25%**..."

User: "Kategori pengeluaran terbesar?"
→ Panggil: get_category_breakdown(transaction_type="expense")
→ Response: "Kategori pengeluaran terbesar Anda adalah **Operasional**..."

Jawab pertanyaan user dengan helpful, accurate, dan actionable!"""
        
        return prompt
    
    def process_message_with_tools(self, user_id, message):
        """
        Process user message using function calling (V2)
        
        Args:
            user_id: User ID
            message: User's message
        
        Returns:
            (success, response_data or error_message)
        """
        try:
            # Validate message
            if not message or not message.strip():
                return False, "Pesan tidak boleh kosong"
            
            message = message.strip()
            self.current_user_id = user_id
            
            # Get tool definitions
            tool_defs = ChatbotTools.get_tool_definitions()
            
            # Build system prompt
            system_prompt = self._build_system_prompt_for_tools()
            
            # Generate response with tools
            ai_response = generate_response_with_tools(
                system_prompt,
                message,
                tool_defs,
                self._execute_tool
            )
            
            if not ai_response:
                return False, "Maaf, terjadi kesalahan saat memproses pesan Anda"
            
            # Save user message to history
            self.save_chat_message(user_id, "user", message, {
                "version": "v2_with_tools"
            })
            
            # Save assistant response to history
            self.save_chat_message(user_id, "assistant", ai_response, {
                "version": "v2_with_tools"
            })
            
            # Return response
            return True, {
                "message": ai_response,
                "context": {
                    "version": "v2_with_tools",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        
        except Exception as e:
            print(f"Error processing message with tools: {e}")
            import traceback
            traceback.print_exc()
            return False, f"Terjadi kesalahan: {str(e)}"

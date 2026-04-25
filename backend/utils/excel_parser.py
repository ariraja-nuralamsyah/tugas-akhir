"""
Excel Parser for Transaction Import
Parses and validates Excel files for bulk transaction import
"""

import pandas as pd
from datetime import datetime
from dateutil import parser as date_parser
import re


def parse_excel(file, merchant_id, categories):
    """
    Parse and validate Excel file for transaction import
    
    Args:
        file: File object (Excel file)
        merchant_id: Merchant ID for validation
        categories: List of active categories for the merchant
        
    Returns:
        tuple: (valid_rows, errors)
            - valid_rows: List of validated transaction dictionaries
            - errors: List of error messages
    """
    errors = []
    valid_rows = []
    
    try:
        # Read Excel file - specifically the "Transaksi" sheet
        try:
            df = pd.read_excel(file, sheet_name='Transaksi')
        except ValueError:
            # If "Transaksi" sheet doesn't exist, try default sheet
            df = pd.read_excel(file)
        
        # Validate required columns
        required_columns = ['Date', 'Type', 'Category', 'Amount']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            return None, [f"Kolom tidak lengkap: {', '.join(missing_columns)}. Pastikan menggunakan template yang benar."]
        
        # Remove empty rows (all NaN)
        df = df.dropna(how='all')
        
        # Validate row count
        if len(df) == 0:
            return None, ["File Excel kosong. Tidak ada data untuk diimport."]
        
        if len(df) > 1000:
            return None, [f"Maksimal 1000 baris per import. File Anda memiliki {len(df)} baris."]
        
        # Get category names for validation
        income_categories = [cat['name'] for cat in categories if cat['type'] == 'income' and cat['is_active']]
        expense_categories = [cat['name'] for cat in categories if cat['type'] == 'expense' and cat['is_active']]
        all_category_names = income_categories + expense_categories
        
        # Create category type mapping
        category_type_map = {}
        for cat in categories:
            if cat['is_active']:
                category_type_map[cat['name']] = cat['type']
        
        # Validate each row
        for idx, row in df.iterrows():
            row_num = idx + 2  # Excel row number (header is row 1, data starts at row 2)
            row_errors = []
            
            # Skip if all required fields are empty (likely example data or empty row)
            if pd.isna(row['Date']) and pd.isna(row['Type']) and pd.isna(row['Category']) and pd.isna(row['Amount']):
                continue
            
            # Skip rows that contain "CATATAN:" in Date field (instruction rows)
            if pd.notna(row['Date']) and 'CATATAN:' in str(row['Date']).upper():
                continue
            
            # Validate Date
            date_val = None
            if pd.isna(row['Date']):
                row_errors.append(f"Baris {row_num}: Tanggal tidak boleh kosong")
            else:
                try:
                    # Try to parse date
                    date_str = str(row['Date'])
                    
                    # Handle various date formats
                    if isinstance(row['Date'], pd.Timestamp):
                        date_val = row['Date'].to_pydatetime()
                    else:
                        # Try DD/MM/YYYY format first
                        try:
                            date_val = datetime.strptime(date_str, '%d/%m/%Y')
                        except ValueError:
                            # Try other common formats
                            date_val = date_parser.parse(date_str, dayfirst=True)
                    
                    # Check if date is not in the future
                    if date_val > datetime.now():
                        row_errors.append(f"Baris {row_num}: Tanggal tidak boleh di masa depan")
                        
                except Exception as e:
                    row_errors.append(f"Baris {row_num}: Format tanggal tidak valid. Gunakan format DD/MM/YYYY (contoh: 15/11/2025)")
            
            # Validate Type
            type_val = None
            if pd.isna(row['Type']):
                row_errors.append(f"Baris {row_num}: Type tidak boleh kosong")
            else:
                type_str = str(row['Type']).strip()
                if type_str not in ['Income', 'Expense']:
                    row_errors.append(f"Baris {row_num}: Type harus 'Income' atau 'Expense', bukan '{type_str}'")
                else:
                    type_val = type_str.lower()
            
            # Validate Category
            category_val = None
            if pd.isna(row['Category']):
                row_errors.append(f"Baris {row_num}: Category tidak boleh kosong")
            else:
                category_str = str(row['Category']).strip()
                if category_str not in all_category_names:
                    row_errors.append(f"Baris {row_num}: Kategori '{category_str}' tidak valid atau tidak aktif")
                else:
                    category_val = category_str
                    
                    # Validate category matches type
                    if type_val and category_val:
                        expected_type = category_type_map.get(category_val)
                        if expected_type and expected_type != type_val:
                            type_label = 'Income' if type_val == 'income' else 'Expense'
                            expected_label = 'Income' if expected_type == 'income' else 'Expense'
                            row_errors.append(f"Baris {row_num}: Kategori '{category_val}' adalah kategori {expected_label}, bukan {type_label}")
            
            # Validate Amount
            amount_val = None
            if pd.isna(row['Amount']):
                row_errors.append(f"Baris {row_num}: Amount tidak boleh kosong")
            else:
                try:
                    # Handle amount - could be number or string
                    if isinstance(row['Amount'], (int, float)):
                        # Already a number
                        amount_val = float(row['Amount'])
                    else:
                        # String - remove currency symbols and thousand separators
                        amount_str = str(row['Amount']).strip()
                        # Remove Rp, spaces
                        amount_str = amount_str.replace('Rp', '').replace(' ', '').strip()
                        # Remove thousand separators (dots in Indonesian format)
                        # But keep decimal separator (comma in Indonesian format)
                        # Convert comma to dot for float parsing
                        amount_str = amount_str.replace('.', '').replace(',', '.')
                        amount_val = float(amount_str)
                    
                    if amount_val <= 0:
                        row_errors.append(f"Baris {row_num}: Amount harus lebih besar dari 0")
                    elif amount_val > 999999999999:  # Max 999 billion
                        row_errors.append(f"Baris {row_num}: Amount terlalu besar (maksimal 999 miliar)")
                except (ValueError, TypeError):
                    row_errors.append(f"Baris {row_num}: Amount harus berupa angka, bukan '{row['Amount']}'")
            
            # Validate Description (optional)
            description_val = ''
            if pd.notna(row.get('Description')):
                description_str = str(row['Description']).strip()
                if len(description_str) > 200:
                    row_errors.append(f"Baris {row_num}: Description maksimal 200 karakter (saat ini: {len(description_str)} karakter)")
                else:
                    description_val = description_str
            
            # If there are errors for this row, add to errors list
            if row_errors:
                errors.extend(row_errors)
            else:
                # All validations passed, add to valid rows
                valid_rows.append({
                    'date': date_val,
                    'type': type_val,
                    'category': category_val,
                    'amount': amount_val,
                    'description': description_val,
                    'row_number': row_num
                })
        
        # If no valid rows found
        if len(valid_rows) == 0 and len(errors) == 0:
            return None, ["Tidak ada data valid untuk diimport. Pastikan Anda telah mengisi data di sheet 'Transaksi'."]
        
        return valid_rows, errors
        
    except Exception as e:
        return None, [f"Error membaca file Excel: {str(e)}. Pastikan file menggunakan format template yang benar."]


def validate_file_format(filename):
    """
    Validate file format
    
    Args:
        filename: Name of the uploaded file
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not filename:
        return False, "Nama file tidak valid"
    
    # Check file extension
    allowed_extensions = ['.xlsx', '.xls']
    file_ext = filename.lower()[filename.rfind('.'):]
    
    if file_ext not in allowed_extensions:
        return False, f"Format file harus .xlsx atau .xls, bukan {file_ext}"
    
    return True, None


def get_import_summary(valid_count, error_count, total_rows):
    """
    Generate import summary message
    
    Args:
        valid_count: Number of successfully imported rows
        error_count: Number of rows with errors
        total_rows: Total rows processed
        
    Returns:
        dict: Summary information
    """
    return {
        'total_rows': total_rows,
        'success_count': valid_count,
        'error_count': error_count,
        'success_rate': round((valid_count / total_rows * 100) if total_rows > 0 else 0, 2)
    }

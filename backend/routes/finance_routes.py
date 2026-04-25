"""
Finance Routes
API endpoints for financial transaction management
"""

from flask import Blueprint, request, jsonify
from services.finance_service import FinanceService
from utils.jwt_utils import token_required, get_current_user_data

# Create blueprint
finance_bp = Blueprint('finance', __name__, url_prefix='/api/finance')

# Initialize finance service
finance_service = FinanceService()

@finance_bp.route('/transactions', methods=['POST'])
@token_required
def create_transaction():
    """
    Create a new transaction
    
    Request Body:
        {
            "type": "income" or "expense",
            "amount": 100000,
            "category": "Penjualan",
            "date": "2025-01-03T10:00:00",
            "description": "Optional description"
        }
    
    Response:
        Success (201):
        {
            "status": "success",
            "message": "Transaksi berhasil dibuat",
            "transaction": {...}
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        # Create transaction with user context
        success, result = finance_service.create_transaction(user, data)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 400
        
        return jsonify({
            'status': 'success',
            'message': 'Transaksi berhasil dibuat',
            'transaction': result
        }), 201
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/transactions', methods=['GET'])
@token_required
def get_transactions():
    """
    Get all transactions with optional filters
    
    Query Parameters:
        - type: 'income' or 'expense'
        - category: category name
        - start_date: ISO format date
        - end_date: ISO format date
    
    Response:
        Success (200):
        {
            "status": "success",
            "count": 10,
            "transactions": [...]
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get query parameters for filters
        filters = {}
        
        if request.args.get('type'):
            filters['type'] = request.args.get('type')
        
        if request.args.get('category'):
            filters['category'] = request.args.get('category')
        
        if request.args.get('start_date'):
            filters['start_date'] = request.args.get('start_date')
        
        if request.args.get('end_date'):
            filters['end_date'] = request.args.get('end_date')
        
        # Get transactions with user context
        transactions = finance_service.get_transactions(user, filters if filters else None)
        
        return jsonify({
            'status': 'success',
            'count': len(transactions),
            'transactions': transactions
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/transactions/<transaction_id>', methods=['GET'])
@token_required
def get_transaction(transaction_id):
    """
    Get a single transaction by ID
    
    Response:
        Success (200):
        {
            "status": "success",
            "transaction": {...}
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get transaction with user context
        success, result = finance_service.get_transaction_by_id(user, transaction_id)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 404
        
        return jsonify({
            'status': 'success',
            'transaction': result
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/transactions/<transaction_id>', methods=['PUT'])
@token_required
def update_transaction(transaction_id):
    """
    Update a transaction
    
    Request Body:
        {
            "type": "income",
            "amount": 150000,
            "category": "Investasi",
            "date": "2025-01-03T10:00:00",
            "description": "Updated description"
        }
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Transaksi berhasil diupdate",
            "transaction": {...}
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Data tidak valid'
            }), 400
        
        # Update transaction with user context
        success, result = finance_service.update_transaction(user, transaction_id, data)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 400
        
        return jsonify({
            'status': 'success',
            'message': 'Transaksi berhasil diupdate',
            'transaction': result
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/transactions/<transaction_id>', methods=['DELETE'])
@token_required
def delete_transaction(transaction_id):
    """
    Delete a transaction
    
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Transaksi berhasil dihapus"
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Delete transaction with user context
        success, message = finance_service.delete_transaction(user, transaction_id)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': message
            }), 404
        
        return jsonify({
            'status': 'success',
            'message': message
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/summary', methods=['GET'])
@token_required
def get_summary():
    """
    Get financial summary
    
    Query Parameters:
        - start_date: ISO format date (optional)
        - end_date: ISO format date (optional)
    
    Response:
        Success (200):
        {
            "status": "success",
            "summary": {
                "total_income": 1000000,
                "total_expense": 500000,
                "balance": 500000,
                "income_by_category": {...},
                "expense_by_category": {...},
                "transaction_count": 10
            }
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get query parameters for filters
        filters = {}
        
        if request.args.get('start_date'):
            filters['start_date'] = request.args.get('start_date')
        
        if request.args.get('end_date'):
            filters['end_date'] = request.args.get('end_date')
        
        # Get summary with user context
        summary = finance_service.get_summary(user, filters if filters else None)
        
        return jsonify({
            'status': 'success',
            'summary': summary
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/summary/<period_type>', methods=['GET'])
@token_required
def get_summary_by_period(period_type):
    """
    Get financial summary by period
    
    Path Parameters:
        - period_type: 'daily', 'weekly', 'monthly', or 'yearly'
    
    Query Parameters:
        - date: ISO format date (optional, defaults to today)
    
    Response:
        Success (200):
        {
            "status": "success",
            "summary": {
                "period_type": "monthly",
                "period_label": "January 2025",
                "total_income": 1000000,
                "total_expense": 500000,
                "balance": 500000,
                ...
            }
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get date parameter
        date = request.args.get('date')
        
        # Get summary by period with user context
        success, result = finance_service.get_summary_by_period(user, period_type, date)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 400
        
        return jsonify({
            'status': 'success',
            'summary': result
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/trends', methods=['GET'])
@token_required
def get_trends():
    """
    Get financial trends over multiple periods
    
    Query Parameters:
        - period_type: 'daily', 'weekly', 'monthly', or 'yearly' (default: 'monthly')
        - count: number of periods (default: 6)
    
    Response:
        Success (200):
        {
            "status": "success",
            "trends": {
                "period_type": "monthly",
                "count": 6,
                "trends": [...]
            }
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get query parameters
        period_type = request.args.get('period_type', 'monthly')
        count = int(request.args.get('count', 6))
        
        # Get trends with user context
        success, result = finance_service.get_trends(user, period_type, count)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': result
            }), 400
        
        return jsonify({
            'status': 'success',
            'trends': result
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/statistics', methods=['GET'])
@token_required
def get_statistics():
    """
    Get overall financial statistics
    
    Response:
        Success (200):
        {
            "status": "success",
            "statistics": {
                "total_transactions": 100,
                "total_income": 10000000,
                "total_expense": 5000000,
                "balance": 5000000,
                "average_income": 200000,
                "average_expense": 100000,
                ...
            }
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get statistics with user context
        statistics = finance_service.get_statistics(user)
        
        return jsonify({
            'status': 'success',
            'statistics': statistics
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/categories', methods=['GET'])
@token_required
def get_categories():
    """
    Get all available categories from database (default + merchant-specific)
    
    Response:
        Success (200):
        {
            "status": "success",
            "categories": [
                {
                    "id": "...",
                    "name": "Penjualan",
                    "type": "income",
                    "is_default": true,
                    "is_active": true,
                    ...
                },
                ...
            ]
        }
    """
    try:
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get categories with user context (default + merchant-specific)
        success, categories = finance_service.get_categories(user)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': categories
            }), 400
        
        return jsonify({
            'status': 'success',
            'categories': categories
        }), 200
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/template/download', methods=['GET'])
@token_required
def download_template():
    """
    Download Excel template for transaction import
    
    Response:
        Success (200): Excel file download
        Error (400/500): JSON error message
    """
    try:
        from flask import send_file
        from datetime import datetime
        from utils.excel_template import generate_template
        
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Get active categories for merchant
        success, categories = finance_service.get_categories(user)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': 'Gagal mengambil kategori'
            }), 400
        
        # Filter only active categories
        active_categories = [cat for cat in categories if cat.get('is_active', True)]
        
        if not active_categories:
            return jsonify({
                'status': 'error',
                'message': 'Tidak ada kategori aktif. Hubungi admin untuk mengaktifkan kategori.'
            }), 400
        
        # Generate template
        excel_file = generate_template(user.get('merchant_id'), active_categories)
        
        # Generate filename with timestamp
        filename = f'template_transaksi_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        
        return send_file(
            excel_file,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

@finance_bp.route('/import', methods=['POST'])
@token_required
def import_transactions():
    """
    Import transactions from Excel file
    
    Request:
        - file: Excel file (multipart/form-data)
        
    Response:
        Success (200):
        {
            "status": "success",
            "message": "Import selesai",
            "summary": {
                "total_rows": 10,
                "success_count": 8,
                "failed_count": 2,
                "success_rate": 80.0
            },
            "errors": ["Baris 5: ...", "Baris 7: ..."]
        }
    """
    try:
        from services.import_service import ImportService
        from utils.excel_parser import parse_excel, validate_file_format
        
        # Get user context from JWT token
        user = get_current_user_data()
        
        if not user:
            return jsonify({
                'status': 'error',
                'message': 'User data tidak ditemukan dalam token'
            }), 401
        
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({
                'status': 'error',
                'message': 'File tidak ditemukan. Pastikan Anda mengupload file Excel.'
            }), 400
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({
                'status': 'error',
                'message': 'Tidak ada file yang dipilih'
            }), 400
        
        # Validate file format
        is_valid, error_message = validate_file_format(file.filename)
        if not is_valid:
            return jsonify({
                'status': 'error',
                'message': error_message
            }), 400
        
        # Get active categories for merchant
        success, categories = finance_service.get_categories(user)
        
        if not success:
            return jsonify({
                'status': 'error',
                'message': 'Gagal mengambil kategori'
            }), 400
        
        # Filter only active categories
        active_categories = [cat for cat in categories if cat.get('is_active', True)]
        
        if not active_categories:
            return jsonify({
                'status': 'error',
                'message': 'Tidak ada kategori aktif. Hubungi admin untuk mengaktifkan kategori.'
            }), 400
        
        # Parse and validate Excel file
        valid_rows, parse_errors = parse_excel(file, user.get('merchant_id'), active_categories)
        
        # If parsing failed completely
        if valid_rows is None:
            return jsonify({
                'status': 'error',
                'message': 'Gagal memproses file Excel',
                'errors': parse_errors
            }), 400
        
        # If no valid rows found
        if len(valid_rows) == 0:
            return jsonify({
                'status': 'error',
                'message': 'Tidak ada data valid untuk diimport',
                'errors': parse_errors
            }), 400
        
        # Import valid transactions
        import_service = ImportService()
        result = import_service.import_transactions(
            user.get('merchant_id'),
            user.get('id'),
            user.get('name'),
            valid_rows
        )
        
        # Combine parse errors with import errors
        all_errors = parse_errors + result.get('errors', [])
        
        # Determine response message
        if result['summary']['success_count'] == 0:
            message = 'Import gagal. Tidak ada transaksi yang berhasil diimport.'
            status_code = 400
        elif result['summary']['failed_count'] == 0 and len(parse_errors) == 0:
            message = f"Import berhasil! {result['summary']['success_count']} transaksi berhasil diimport."
            status_code = 200
        else:
            message = f"Import selesai dengan {result['summary']['success_count']} sukses dan {result['summary']['failed_count'] + len(parse_errors)} error."
            status_code = 200
        
        return jsonify({
            'status': 'success' if result['summary']['success_count'] > 0 else 'error',
            'message': message,
            'summary': result['summary'],
            'errors': all_errors if all_errors else []
        }), status_code
    
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Terjadi kesalahan: {str(e)}'
        }), 500

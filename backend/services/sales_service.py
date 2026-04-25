"""
Sales Service
Business logic for POS sales transactions
"""

from datetime import datetime
from bson import ObjectId
from models.transaction_model import TransactionModel
from models.transaction_detail_model import TransactionDetailModel
from models.product_model import ProductModel
from models.category_model import CategoryModel

class SalesService:
    """Service for managing POS sales"""
    
    @staticmethod
    def process_checkout(cart_items, user):
        """
        Process POS checkout - create transaction with details
        
        Args:
            cart_items (list): List of cart items with product_id and quantity
            user (dict): Current user
            
        Returns:
            dict: Created transaction with details
        """
        # Validate cart items
        if not cart_items or len(cart_items) == 0:
            raise ValueError('Keranjang belanja kosong')
        
        # Get all products and validate stock
        product_ids = [item['product_id'] for item in cart_items]
        products = {}
        stock_validations = []
        
        for product_id in product_ids:
            product = ProductModel.get_product_by_id(product_id, user['merchant_id'])
            if not product:
                raise ValueError(f'Produk tidak ditemukan')
            if not product.get('is_active', True):
                raise ValueError(f'Produk "{product["name"]}" tidak aktif')
            products[str(product['_id'])] = product
        
        # Validate stock availability for all items
        for item in cart_items:
            product_id = item['product_id']
            quantity = int(item['quantity'])
            
            is_available, available_qty, product = ProductModel.check_stock_availability(
                product_id, user['merchant_id'], quantity
            )
            
            if not is_available:
                product_name = products[product_id]['name']
                raise ValueError(
                    f'Stock tidak cukup untuk "{product_name}". '
                    f'Tersedia: {available_qty}, Diminta: {quantity}'
                )
            
            stock_validations.append({
                'product_id': product_id,
                'quantity': quantity,
                'available': available_qty
            })
        
        # Calculate total and prepare details
        total_amount = 0
        details_data = []
        
        for item in cart_items:
            product_id = item['product_id']
            quantity = int(item['quantity'])
            
            if quantity <= 0:
                raise ValueError('Quantity harus lebih besar dari 0')
            
            product = products[product_id]
            price = float(product['price'])
            subtotal = price * quantity
            total_amount += subtotal
            
            details_data.append({
                'product_id': product_id,
                'product_name': product['name'],
                'product_price': price,
                'quantity': quantity,
                'subtotal': subtotal
            })
        
        # Get "Penjualan" category (income)
        category_model = CategoryModel()
        category = category_model.get_category_by_name('Penjualan', user['merchant_id'])
        if not category:
            # Create default "Penjualan" category if not exists
            success, result = category_model.create_category(
                merchant_id=user['merchant_id'],
                user_id=str(user['_id']),
                user_name=user['name'],
                name='Penjualan',
                category_type='income',
                is_default=False
            )
            if success:
                category = result
                # Add _id for compatibility
                category['_id'] = ObjectId(category['id'])
            else:
                raise ValueError(f'Gagal membuat kategori Penjualan: {result}')
        
        # Create transaction using TransactionModel instance
        transaction_model = TransactionModel()
        success, transaction = transaction_model.create_transaction(
            user_id=str(user['_id']),
            merchant_id=str(user['merchant_id']),
            user_name=user['name'],
            transaction_type='income',
            amount=total_amount,
            category_id=str(category['_id']),
            date=datetime.utcnow(),  # Use server local time instead of UTC
            description=f'Penjualan POS - {len(cart_items)} item'
        )
        
        if not success:
            raise ValueError(f'Gagal membuat transaksi: {transaction}')
        transaction_id = transaction['id']
        
        # Create transaction details
        for detail in details_data:
            detail['transaction_id'] = transaction_id
        
        detail_ids = TransactionDetailModel.create_details(details_data)
        
        # Update product quantities (subtract stock)
        for item in cart_items:
            product_id = item['product_id']
            quantity = int(item['quantity'])
            
            success, result = ProductModel.update_quantity(
                product_id, 
                user['merchant_id'], 
                quantity, 
                operation='subtract'
            )
            
            if not success:
                # Rollback transaction if stock update fails
                # In production, use proper transaction management
                raise ValueError(f'Gagal update stock: {result}')
        
        # Add _id for compatibility
        transaction['_id'] = transaction_id
        
        # Add details to response
        transaction['details'] = details_data
        transaction['detail_count'] = len(details_data)
        
        return transaction
    
    @staticmethod
    def get_transaction_details(transaction_id, user):
        """
        Get transaction details
        
        Args:
            transaction_id (str): Transaction ID
            user (dict): Current user
            
        Returns:
            list: List of transaction details
        """
        # Verify transaction belongs to user's merchant
        transaction_model = TransactionModel()
        transaction = transaction_model.get_transaction_by_id(user['merchant_id'], transaction_id)
        if not transaction:
            raise ValueError('Transaksi tidak ditemukan')
        
        # Get details
        details = TransactionDetailModel.get_details_by_transaction(transaction_id)
        
        # Convert ObjectId to string
        for detail in details:
            detail['_id'] = str(detail['_id'])
            detail['transaction_id'] = str(detail['transaction_id'])
            detail['product_id'] = str(detail['product_id'])
        
        return details
    
    @staticmethod
    def validate_permission(user, action='read'):
        """
        Validate user permission for sales operations
        
        Args:
            user (dict): Current user
            action (str): Action to perform (read, create)
            
        Returns:
            bool: True if allowed
        """
        role = user.get('role', '')
        
        # Super admin cannot access sales
        if role == 'super_admin':
            return False
        
        # Admin merchant can do everything
        if role == 'admin_merchant':
            return True
        
        # Accountant can create sales
        if role == 'accountant_merchant':
            if action in ['read', 'create']:
                return True
            return False
        
        return False

"""
Product Model
Handles product data operations for the POS system
"""

from datetime import datetime
from bson import ObjectId
from utils.db import get_db

class ProductModel:
    """Model for managing products"""
    
    @staticmethod
    def create_product(product_data):
        """
        Create a new product
        
        Args:
            product_data (dict): Product information
            
        Returns:
            dict: Created product with _id
        """
        db = get_db()
        
        # Prepare product document
        product = {
            'merchant_id': ObjectId(product_data['merchant_id']),
            'name': product_data['name'],
            'image': product_data.get('image', ''),  # Base64 encoded image
            'price': float(product_data['price']),
            'quantity': int(product_data.get('quantity', 0)),  # Stock quantity
            'track_quantity': product_data.get('track_quantity', True),  # Track stock
            'low_stock_threshold': int(product_data.get('low_stock_threshold', 5)),  # Low stock warning
            'is_active': product_data.get('is_active', True),
            'created_by': ObjectId(product_data['created_by']),
            'created_by_name': product_data['created_by_name'],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        # Insert product
        result = db.products.insert_one(product)
        product['_id'] = result.inserted_id
        
        return product
    
    @staticmethod
    def get_product_by_id(product_id, merchant_id):
        """
        Get a single product by ID
        
        Args:
            product_id (str): Product ID
            merchant_id (str): Merchant ID for data isolation
            
        Returns:
            dict: Product data or None
        """
        db = get_db()
        
        product = db.products.find_one({
            '_id': ObjectId(product_id),
            'merchant_id': ObjectId(merchant_id)
        })
        
        return product
    
    @staticmethod
    def get_products(merchant_id, filters=None):
        """
        Get all products for a merchant with optional filters
        
        Args:
            merchant_id (str): Merchant ID
            filters (dict): Optional filters (is_active, search)
            
        Returns:
            list: List of products
        """
        db = get_db()
        
        # Build query
        query = {'merchant_id': ObjectId(merchant_id)}
        
        if filters:
            # Filter by active status
            if 'is_active' in filters:
                query['is_active'] = filters['is_active']
            
            # Search by name
            if 'search' in filters and filters['search']:
                query['name'] = {'$regex': filters['search'], '$options': 'i'}
        
        # Get products sorted by name
        products = list(db.products.find(query).sort('name', 1))
        
        return products
    
    @staticmethod
    def update_product(product_id, merchant_id, update_data):
        """
        Update a product
        
        Args:
            product_id (str): Product ID
            merchant_id (str): Merchant ID for data isolation
            update_data (dict): Fields to update
            
        Returns:
            bool: True if updated, False otherwise
        """
        db = get_db()
        
        # Prepare update document
        update_doc = {
            'updated_at': datetime.utcnow()
        }
        
        # Add fields to update
        if 'name' in update_data:
            update_doc['name'] = update_data['name']
        if 'image' in update_data:
            update_doc['image'] = update_data['image']
        if 'price' in update_data:
            update_doc['price'] = float(update_data['price'])
        if 'quantity' in update_data:
            update_doc['quantity'] = int(update_data['quantity'])
        if 'track_quantity' in update_data:
            update_doc['track_quantity'] = update_data['track_quantity']
        if 'low_stock_threshold' in update_data:
            update_doc['low_stock_threshold'] = int(update_data['low_stock_threshold'])
        if 'is_active' in update_data:
            update_doc['is_active'] = update_data['is_active']
        
        # Update product
        result = db.products.update_one(
            {
                '_id': ObjectId(product_id),
                'merchant_id': ObjectId(merchant_id)
            },
            {'$set': update_doc}
        )
        
        return result.modified_count > 0
    
    @staticmethod
    def delete_product(product_id, merchant_id):
        """
        Delete a product
        
        Args:
            product_id (str): Product ID
            merchant_id (str): Merchant ID for data isolation
            
        Returns:
            bool: True if deleted, False otherwise
        """
        db = get_db()
        
        # Check if product is used in any transaction details
        details_count = db.transaction_details.count_documents({
            'product_id': ObjectId(product_id)
        })
        
        if details_count > 0:
            raise ValueError('Tidak dapat menghapus produk yang sudah digunakan dalam transaksi')
        
        # Delete product
        result = db.products.delete_one({
            '_id': ObjectId(product_id),
            'merchant_id': ObjectId(merchant_id)
        })
        
        return result.deleted_count > 0
    
    @staticmethod
    def toggle_active(product_id, merchant_id):
        """
        Toggle product active status
        
        Args:
            product_id (str): Product ID
            merchant_id (str): Merchant ID for data isolation
            
        Returns:
            bool: New active status
        """
        db = get_db()
        
        # Get current product
        product = db.products.find_one({
            '_id': ObjectId(product_id),
            'merchant_id': ObjectId(merchant_id)
        })
        
        if not product:
            return None
        
        # Toggle status
        new_status = not product.get('is_active', True)
        
        # Update product
        db.products.update_one(
            {
                '_id': ObjectId(product_id),
                'merchant_id': ObjectId(merchant_id)
            },
            {
                '$set': {
                    'is_active': new_status,
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        return new_status
    
    @staticmethod
    def validate_product_data(data, is_update=False):
        """
        Validate product data
        
        Args:
            data (dict): Product data to validate
            is_update (bool): Whether this is an update operation
            
        Returns:
            tuple: (is_valid, error_message)
        """
        # Required fields for create
        if not is_update:
            if not data.get('name'):
                return False, 'Nama produk wajib diisi'
            if not data.get('price'):
                return False, 'Harga produk wajib diisi'
        
        # Validate name
        if 'name' in data:
            if not data['name'] or len(data['name'].strip()) == 0:
                return False, 'Nama produk tidak boleh kosong'
            if len(data['name']) > 100:
                return False, 'Nama produk maksimal 100 karakter'
        
        # Validate price
        if 'price' in data:
            try:
                price = float(data['price'])
                if price <= 0:
                    return False, 'Harga produk harus lebih besar dari 0'
                if price > 999999999:
                    return False, 'Harga produk terlalu besar'
            except (ValueError, TypeError):
                return False, 'Harga produk tidak valid'
        
        # Validate quantity
        if 'quantity' in data:
            try:
                quantity = int(data['quantity'])
                if quantity < 0:
                    return False, 'Quantity tidak boleh negatif'
                if quantity > 999999:
                    return False, 'Quantity terlalu besar'
            except (ValueError, TypeError):
                return False, 'Quantity tidak valid'
        
        # Validate low_stock_threshold
        if 'low_stock_threshold' in data:
            try:
                threshold = int(data['low_stock_threshold'])
                if threshold < 0:
                    return False, 'Low stock threshold tidak boleh negatif'
            except (ValueError, TypeError):
                return False, 'Low stock threshold tidak valid'
        
        # Validate image (if provided)
        if 'image' in data and data['image']:
            image = data['image']
            # Check if it's base64
            if not image.startswith('data:image/'):
                return False, 'Format gambar tidak valid'
            # Check size (rough estimate: base64 is ~1.37x original size)
            # Max 5MB original = ~6.85MB base64
            if len(image) > 7000000:  # ~7MB base64
                return False, 'Ukuran gambar terlalu besar (maksimal 5MB)'
        
        return True, None
    
    @staticmethod
    def create_indexes():
        """Create indexes for products collection"""
        db = get_db()
        
        # Index for merchant_id + name (for listing and search)
        db.products.create_index([('merchant_id', 1), ('name', 1)])
        
        # Index for merchant_id + is_active (for filtering)
        db.products.create_index([('merchant_id', 1), ('is_active', 1)])
        
        # Index for merchant_id + created_at (for sorting)
        db.products.create_index([('merchant_id', 1), ('created_at', -1)])
        
        print("Product indexes created successfully")
    
    @staticmethod
    def check_stock_availability(product_id, merchant_id, required_quantity):
        """
        Check if product has sufficient stock
        
        Args:
            product_id (str): Product ID
            merchant_id (str): Merchant ID
            required_quantity (int): Required quantity
            
        Returns:
            tuple: (is_available, available_quantity, product)
        """
        db = get_db()
        
        product = db.products.find_one({
            '_id': ObjectId(product_id),
            'merchant_id': ObjectId(merchant_id)
        })
        
        if not product:
            return False, 0, None
        
        # If product doesn't track quantity, always available
        if not product.get('track_quantity', True):
            return True, 999999, product
        
        available_quantity = product.get('quantity', 0)
        is_available = available_quantity >= required_quantity
        
        return is_available, available_quantity, product
    
    @staticmethod
    def update_quantity(product_id, merchant_id, quantity_change, operation='subtract'):
        """
        Update product quantity (add or subtract)
        
        Args:
            product_id (str): Product ID
            merchant_id (str): Merchant ID
            quantity_change (int): Amount to change
            operation (str): 'subtract' or 'add'
            
        Returns:
            tuple: (success, new_quantity or error_message)
        """
        db = get_db()
        
        product = db.products.find_one({
            '_id': ObjectId(product_id),
            'merchant_id': ObjectId(merchant_id)
        })
        
        if not product:
            return False, 'Produk tidak ditemukan'
        
        # If product doesn't track quantity, skip update
        if not product.get('track_quantity', True):
            return True, 999999
        
        current_quantity = product.get('quantity', 0)
        
        if operation == 'subtract':
            new_quantity = current_quantity - quantity_change
            if new_quantity < 0:
                return False, f'Stock tidak cukup. Tersedia: {current_quantity}, Diminta: {quantity_change}'
        else:  # add
            new_quantity = current_quantity + quantity_change
        
        # Update quantity
        result = db.products.update_one(
            {
                '_id': ObjectId(product_id),
                'merchant_id': ObjectId(merchant_id)
            },
            {
                '$set': {
                    'quantity': new_quantity,
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        if result.modified_count > 0:
            return True, new_quantity
        else:
            return False, 'Gagal update quantity'
    
    @staticmethod
    def get_low_stock_products(merchant_id):
        """
        Get products with low stock
        
        Args:
            merchant_id (str): Merchant ID
            
        Returns:
            list: Products with quantity <= low_stock_threshold
        """
        db = get_db()
        
        # Find products where quantity <= low_stock_threshold and track_quantity is True
        products = list(db.products.find({
            'merchant_id': ObjectId(merchant_id),
            'track_quantity': True,
            '$expr': {'$lte': ['$quantity', '$low_stock_threshold']}
        }).sort('quantity', 1))
        
        return products

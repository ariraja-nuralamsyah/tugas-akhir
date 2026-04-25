"""
Product Service
Business logic for product management
"""

from models.product_model import ProductModel
from bson import ObjectId

class ProductService:
    """Service for managing products"""
    
    @staticmethod
    def create_product(product_data, user):
        """
        Create a new product
        
        Args:
            product_data (dict): Product information
            user (dict): Current user
            
        Returns:
            dict: Created product
        """
        # Validate product data
        is_valid, error_msg = ProductModel.validate_product_data(product_data)
        if not is_valid:
            raise ValueError(error_msg)
        
        # Add merchant_id and creator info
        product_data['merchant_id'] = user['merchant_id']
        product_data['created_by'] = user['_id']
        product_data['created_by_name'] = user['name']
        
        # Create product
        product = ProductModel.create_product(product_data)
        
        # Convert ObjectId to string for JSON serialization
        product['_id'] = str(product['_id'])
        product['merchant_id'] = str(product['merchant_id'])
        product['created_by'] = str(product['created_by'])
        
        return product
    
    @staticmethod
    def get_product(product_id, user):
        """
        Get a single product
        
        Args:
            product_id (str): Product ID
            user (dict): Current user
            
        Returns:
            dict: Product data
        """
        product = ProductModel.get_product_by_id(product_id, user['merchant_id'])
        
        if not product:
            raise ValueError('Produk tidak ditemukan')
        
        # Convert ObjectId to string
        product['_id'] = str(product['_id'])
        product['merchant_id'] = str(product['merchant_id'])
        product['created_by'] = str(product['created_by'])
        
        return product
    
    @staticmethod
    def get_products(user, filters=None):
        """
        Get all products for current merchant
        
        Args:
            user (dict): Current user
            filters (dict): Optional filters
            
        Returns:
            list: List of products
        """
        products = ProductModel.get_products(user['merchant_id'], filters)
        
        # Convert ObjectId to string
        for product in products:
            product['_id'] = str(product['_id'])
            product['merchant_id'] = str(product['merchant_id'])
            product['created_by'] = str(product['created_by'])
        
        return products
    
    @staticmethod
    def update_product(product_id, update_data, user):
        """
        Update a product
        
        Args:
            product_id (str): Product ID
            update_data (dict): Fields to update
            user (dict): Current user
            
        Returns:
            dict: Updated product
        """
        # Check if product exists
        product = ProductModel.get_product_by_id(product_id, user['merchant_id'])
        if not product:
            raise ValueError('Produk tidak ditemukan')
        
        # Validate update data
        is_valid, error_msg = ProductModel.validate_product_data(update_data, is_update=True)
        if not is_valid:
            raise ValueError(error_msg)
        
        # Update product
        success = ProductModel.update_product(product_id, user['merchant_id'], update_data)
        
        if not success:
            raise ValueError('Gagal mengupdate produk')
        
        # Get updated product
        updated_product = ProductModel.get_product_by_id(product_id, user['merchant_id'])
        
        # Convert ObjectId to string
        updated_product['_id'] = str(updated_product['_id'])
        updated_product['merchant_id'] = str(updated_product['merchant_id'])
        updated_product['created_by'] = str(updated_product['created_by'])
        
        return updated_product
    
    @staticmethod
    def delete_product(product_id, user):
        """
        Delete a product
        
        Args:
            product_id (str): Product ID
            user (dict): Current user
            
        Returns:
            bool: True if deleted
        """
        # Check if product exists
        product = ProductModel.get_product_by_id(product_id, user['merchant_id'])
        if not product:
            raise ValueError('Produk tidak ditemukan')
        
        # Check permission (only admin can delete)
        if user['role'] not in ['super_admin', 'admin_merchant']:
            raise PermissionError('Anda tidak memiliki izin untuk menghapus produk')
        
        # Delete product
        try:
            success = ProductModel.delete_product(product_id, user['merchant_id'])
            if not success:
                raise ValueError('Gagal menghapus produk')
            return True
        except ValueError as e:
            # Re-raise validation errors (e.g., product used in transactions)
            raise e
    
    @staticmethod
    def toggle_active(product_id, user):
        """
        Toggle product active status
        
        Args:
            product_id (str): Product ID
            user (dict): Current user
            
        Returns:
            dict: Updated product with new status
        """
        # Check if product exists
        product = ProductModel.get_product_by_id(product_id, user['merchant_id'])
        if not product:
            raise ValueError('Produk tidak ditemukan')
        
        # Check permission (only admin can toggle)
        if user['role'] not in ['super_admin', 'admin_merchant']:
            raise PermissionError('Anda tidak memiliki izin untuk mengubah status produk')
        
        # Toggle status
        new_status = ProductModel.toggle_active(product_id, user['merchant_id'])
        
        if new_status is None:
            raise ValueError('Gagal mengubah status produk')
        
        # Get updated product
        updated_product = ProductModel.get_product_by_id(product_id, user['merchant_id'])
        
        # Convert ObjectId to string
        updated_product['_id'] = str(updated_product['_id'])
        updated_product['merchant_id'] = str(updated_product['merchant_id'])
        updated_product['created_by'] = str(updated_product['created_by'])
        
        return updated_product
    
    @staticmethod
    def validate_permission(user, action='read'):
        """
        Validate user permission for product operations
        
        Args:
            user (dict): Current user
            action (str): Action to perform (read, create, update, delete)
            
        Returns:
            bool: True if allowed
        """
        role = user.get('role', '')
        
        # Super admin can do everything
        if role == 'super_admin':
            return True
        
        # Admin merchant can do everything
        if role == 'admin_merchant':
            return True
        
        # Accountant can only read
        if role == 'accountant_merchant':
            if action == 'read':
                return True
            return False
        
        return False

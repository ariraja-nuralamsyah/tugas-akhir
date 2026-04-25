"""
Category Service
Business logic for category management with multi-tenant support
"""

from models.category_model import CategoryModel
from utils.rbac import check_permission

class CategoryService:
    """Service for managing categories"""
    
    def __init__(self):
        self.category_model = CategoryModel()
    
    def get_categories(self, user, category_type=None, include_inactive=False):
        """
        Get categories for user's merchant
        Returns: (success, categories or error_message)
        """
        try:
            # Super admin sees only default categories
            if user['role'] == 'super_admin':
                merchant_id = None
            else:
                merchant_id = user.get('merchant_id')
                if not merchant_id:
                    return False, "Merchant ID tidak ditemukan"
            
            categories = self.category_model.get_categories(
                merchant_id=merchant_id,
                category_type=category_type,
                include_inactive=include_inactive
            )
            
            return True, categories
        
        except Exception as e:
            return False, f"Gagal mengambil kategori: {str(e)}"
    
    def get_category_by_id(self, user, category_id):
        """
        Get single category by ID
        Returns: (success, category or error_message)
        """
        try:
            category = self.category_model.get_category_by_id(category_id)
            
            if not category:
                return False, "Kategori tidak ditemukan"
            
            # Check access permission
            if user['role'] == 'super_admin':
                # Super admin can only access default categories
                if not category['is_default']:
                    return False, "Akses ditolak"
            else:
                # Merchant users can access default or their own categories
                if not category['is_default']:
                    if category['merchant_id'] != user.get('merchant_id'):
                        return False, "Akses ditolak"
            
            return True, category
        
        except Exception as e:
            return False, f"Gagal mengambil kategori: {str(e)}"
    
    def create_category(self, user, name, category_type):
        """
        Create a new category
        Super admin creates default categories
        Admin merchant creates custom categories
        Returns: (success, category or error_message)
        """
        try:
            # Check permission
            if user['role'] == 'super_admin':
                # Super admin creates default categories
                merchant_id = None
                is_default = True
            elif user['role'] == 'admin_merchant':
                # Admin merchant creates custom categories
                merchant_id = user.get('merchant_id')
                if not merchant_id:
                    return False, "Merchant ID tidak ditemukan"
                is_default = False
            else:
                return False, "Anda tidak memiliki izin untuk membuat kategori"
            
            # Create category
            success, result = self.category_model.create_category(
                merchant_id=merchant_id,
                user_id=user['_id'],
                user_name=user['name'],
                name=name,
                category_type=category_type,
                is_default=is_default
            )
            
            return success, result
        
        except Exception as e:
            return False, f"Gagal membuat kategori: {str(e)}"
    
    def update_category(self, user, category_id, name):
        """
        Update category name and sync to all related transactions
        Returns: (success, message)
        """
        try:
            # Get category first
            category = self.category_model.get_category_by_id(category_id)
            
            if not category:
                return False, "Kategori tidak ditemukan"
            
            # Check permission
            if category['is_default']:
                # Only super admin can update default categories
                if user['role'] != 'super_admin':
                    return False, "Hanya super admin yang bisa mengubah kategori default"
            else:
                # Admin merchant can only update their own categories
                if user['role'] != 'admin_merchant':
                    return False, "Anda tidak memiliki izin untuk mengubah kategori"

                if str(category['merchant_id']) != str(user.get('merchant_id')):
                    return False, "Anda tidak memiliki akses ke kategori ini"
            
            # Update category
            success, message = self.category_model.update_category(
                category_id=category_id,
                name=name
            )
            
            if not success:
                return False, message
            
            # Sync category name to all transactions (denormalization consistency)
            sync_success, sync_result = self.category_model.sync_category_name_to_transactions(
                category_id=category_id,
                new_name=name
            )
            
            if sync_success:
                if sync_result > 0:
                    return True, f"Kategori berhasil diupdate dan {sync_result} transaksi telah disinkronkan"
                else:
                    return True, "Kategori berhasil diupdate (tidak ada transaksi yang perlu disinkronkan)"
            else:
                # Category updated but sync failed - still return success but with warning
                return True, f"Kategori berhasil diupdate, tapi gagal sinkronisasi ke transaksi: {sync_result}"
        
        except Exception as e:
            return False, f"Gagal update kategori: {str(e)}"
    
    def toggle_category(self, user, category_id, is_active):
        """
        Toggle category active status
        Admin merchant can toggle default categories (for their merchant)
        Super admin can toggle default categories (globally)
        Returns: (success, message)
        """
        try:
            # Get category first
            category = self.category_model.get_category_by_id(category_id)
            
            if not category:
                return False, "Kategori tidak ditemukan"
            
            # Check permission
            if category['is_default']:
                # Both super admin and admin merchant can toggle default categories
                if user['role'] not in ['super_admin', 'admin_merchant']:
                    return False, "Anda tidak memiliki izin untuk mengubah status kategori"
            else:
                # Only admin merchant can toggle their own custom categories
                if user['role'] != 'admin_merchant':
                    return False, "Anda tidak memiliki izin untuk mengubah status kategori"
                
                if str(category['merchant_id']) != str(user.get('merchant_id')):
                    return False, "Anda tidak memiliki akses ke kategori ini"
            
            # Toggle active status
            success, message = self.category_model.toggle_active(
                category_id=category_id,
                is_active=is_active
            )
            
            return success, message
        
        except Exception as e:
            return False, f"Gagal mengubah status kategori: {str(e)}"
    
    def delete_category(self, user, category_id):
        """
        Delete a category
        Cannot delete if used in transactions
        Cannot delete default categories (admin merchant)
        Returns: (success, message)
        """
        try:
            # Get category first
            category = self.category_model.get_category_by_id(category_id)
            
            if not category:
                return False, "Kategori tidak ditemukan"
            
            # Check permission
            if category['is_default']:
                # Only super admin can delete default categories
                if user['role'] != 'super_admin':
                    return False, "Kategori default tidak bisa dihapus oleh admin merchant"
            else:
                # Admin merchant can only delete their own categories
                if user['role'] != 'admin_merchant':
                    return False, "Anda tidak memiliki izin untuk menghapus kategori"
                
                if str(category['merchant_id']) != str(user.get('merchant_id')):
                    return False, "Anda tidak memiliki akses ke kategori ini"
            
            # Check if category is being used in transactions
            if category['is_default']:
                # For default categories, check usage across ALL merchants
                is_used, count = self.category_model.check_category_usage_all_merchants(
                    category_name=category['name']
                )
                
                if is_used:
                    return False, f"Kategori tidak bisa dihapus karena masih digunakan oleh {count} transaksi di semua merchant"
            else:
                # For custom categories, check usage in specific merchant only
                merchant_id = user.get('merchant_id')
                
                if merchant_id:
                    is_used, count = self.category_model.check_category_usage(
                        category_name=category['name'],
                        merchant_id=merchant_id
                    )
                    
                    if is_used:
                        return False, f"Kategori tidak bisa dihapus karena masih digunakan oleh {count} transaksi"
            
            # Delete category
            success, message = self.category_model.delete_category(category_id)
            
            return success, message
        
        except Exception as e:
            return False, f"Gagal menghapus kategori: {str(e)}"
    
    def validate_category(self, merchant_id, category_name, category_type):
        """
        Validate if category exists and is active for merchant
        Used by finance service when creating/updating transactions
        Returns: (is_valid, error_message)
        """
        try:
            # Get all active categories for merchant
            categories = self.category_model.get_categories(
                merchant_id=merchant_id,
                category_type=category_type,
                include_inactive=False
            )
            
            # Check if category exists in the list
            category_names = [cat['name'] for cat in categories]
            
            if category_name not in category_names:
                return False, f"Kategori '{category_name}' tidak valid atau tidak aktif"
            
            return True, None
        
        except Exception as e:
            return False, f"Gagal validasi kategori: {str(e)}"

"""
Audit Service
Handles audit trail operations and logging
"""

from models.audit_log_model import AuditLogModel

class AuditService:
    """Service for handling audit trail operations"""
    
    def __init__(self):
        self.audit_model = AuditLogModel()
    
    def log_transaction_create(self, merchant_id, user_id, user_name, transaction_id, 
                               transaction_data, ip_address=None, user_agent=None):
        """
        Log transaction creation
        
        Args:
            merchant_id: Merchant ID
            user_id: User ID
            user_name: User name
            transaction_id: Created transaction ID
            transaction_data: Transaction data
            ip_address: IP address (optional)
            user_agent: User agent (optional)
        
        Returns:
            (success, audit_log_id or error_message)
        """
        changes = {
            "new": {
                "type": transaction_data.get("type"),
                "amount": transaction_data.get("amount"),
                "category": transaction_data.get("category"),
                "date": transaction_data.get("date"),
                "description": transaction_data.get("description", "")
            }
        }
        
        return self.audit_model.log_action(
            merchant_id=merchant_id,
            user_id=user_id,
            user_name=user_name,
            action=AuditLogModel.ACTION_CREATE,
            resource=AuditLogModel.RESOURCE_TRANSACTION,
            resource_id=transaction_id,
            changes=changes,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    def log_transaction_update(self, merchant_id, user_id, user_name, transaction_id,
                               old_data, new_data, ip_address=None, user_agent=None):
        """
        Log transaction update
        
        Args:
            merchant_id: Merchant ID
            user_id: User ID
            user_name: User name
            transaction_id: Updated transaction ID
            old_data: Old transaction data
            new_data: New transaction data
            ip_address: IP address (optional)
            user_agent: User agent (optional)
        
        Returns:
            (success, audit_log_id or error_message)
        """
        # Track only changed fields
        changes = {
            "old": {},
            "new": {}
        }
        
        fields_to_track = ['type', 'amount', 'category', 'date', 'description']
        
        for field in fields_to_track:
            old_value = old_data.get(field)
            new_value = new_data.get(field)
            
            if old_value != new_value:
                changes["old"][field] = old_value
                changes["new"][field] = new_value
        
        # Only log if there are actual changes
        if not changes["old"]:
            return True, None
        
        return self.audit_model.log_action(
            merchant_id=merchant_id,
            user_id=user_id,
            user_name=user_name,
            action=AuditLogModel.ACTION_UPDATE,
            resource=AuditLogModel.RESOURCE_TRANSACTION,
            resource_id=transaction_id,
            changes=changes,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    def log_transaction_delete(self, merchant_id, user_id, user_name, transaction_id,
                               transaction_data, ip_address=None, user_agent=None):
        """
        Log transaction deletion
        
        Args:
            merchant_id: Merchant ID
            user_id: User ID
            user_name: User name
            transaction_id: Deleted transaction ID
            transaction_data: Transaction data before deletion
            ip_address: IP address (optional)
            user_agent: User agent (optional)
        
        Returns:
            (success, audit_log_id or error_message)
        """
        changes = {
            "old": {
                "type": transaction_data.get("type"),
                "amount": transaction_data.get("amount"),
                "category": transaction_data.get("category"),
                "date": transaction_data.get("date"),
                "description": transaction_data.get("description", "")
            }
        }
        
        return self.audit_model.log_action(
            merchant_id=merchant_id,
            user_id=user_id,
            user_name=user_name,
            action=AuditLogModel.ACTION_DELETE,
            resource=AuditLogModel.RESOURCE_TRANSACTION,
            resource_id=transaction_id,
            changes=changes,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    def get_audit_logs(self, merchant_id, filters=None, limit=100):
        """
        Get audit logs for a merchant
        
        Args:
            merchant_id: Merchant ID
            filters: Optional filters
            limit: Maximum number of logs
        
        Returns:
            list of audit logs
        """
        return self.audit_model.get_audit_logs(merchant_id, filters, limit)
    
    def get_transaction_audit_trail(self, transaction_id, limit=50):
        """
        Get complete audit trail for a transaction
        
        Args:
            transaction_id: Transaction ID
            limit: Maximum number of logs
        
        Returns:
            list of audit logs
        """
        return self.audit_model.get_resource_audit_trail(
            AuditLogModel.RESOURCE_TRANSACTION,
            transaction_id,
            limit
        )
    
    def get_user_activity(self, user_id, limit=100):
        """
        Get all activity by a user
        
        Args:
            user_id: User ID
            limit: Maximum number of logs
        
        Returns:
            list of audit logs
        """
        return self.audit_model.get_user_activity(user_id, limit)

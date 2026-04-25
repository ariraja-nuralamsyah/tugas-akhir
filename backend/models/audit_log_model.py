"""
Audit Log Model
Handles audit trail logging for tracking all changes to resources
"""

from datetime import datetime
from bson import ObjectId
from utils.db import get_db

class AuditLogModel:
    """Audit log model for tracking resource changes"""
    
    # Action types
    ACTION_CREATE = 'create'
    ACTION_UPDATE = 'update'
    ACTION_DELETE = 'delete'
    
    # Resource types
    RESOURCE_TRANSACTION = 'transaction'
    RESOURCE_USER = 'user'
    RESOURCE_MERCHANT = 'merchant'
    
    def __init__(self):
        self.db = get_db()
        self.collection = self.db.audit_logs
        self._ensure_indexes()
    
    def _ensure_indexes(self):
        """Create necessary indexes for audit_logs collection"""
        try:
            self.collection.create_index("merchant_id")
            self.collection.create_index("user_id")
            self.collection.create_index("resource")
            self.collection.create_index("resource_id")
            self.collection.create_index([("merchant_id", 1), ("timestamp", -1)])
            self.collection.create_index([("resource", 1), ("resource_id", 1), ("timestamp", -1)])
            print("✓ Audit log indexes created successfully")
        except Exception as e:
            print(f"Note: Audit log indexes may already exist - {e}")
    
    def log_action(self, merchant_id, user_id, user_name, action, resource, resource_id, 
                   changes=None, ip_address=None, user_agent=None):
        """
        Log an action to the audit trail
        
        Args:
            merchant_id: Merchant ID
            user_id: User ID who performed the action
            user_name: User name
            action: Action type (create, update, delete)
            resource: Resource type (transaction, user, merchant)
            resource_id: ID of the resource
            changes: Dict with old and new values (optional)
            ip_address: IP address of the user (optional)
            user_agent: User agent string (optional)
        
        Returns:
            (success, audit_log_id or error_message)
        """
        try:
            audit_log = {
                "merchant_id": ObjectId(merchant_id) if merchant_id else None,
                "user_id": ObjectId(user_id),
                "user_name": user_name,
                "action": action,
                "resource": resource,
                "resource_id": ObjectId(resource_id),
                "changes": changes or {},
                "ip_address": ip_address,
                "user_agent": user_agent,
                "timestamp": datetime.utcnow()
            }
            
            result = self.collection.insert_one(audit_log)
            return True, str(result.inserted_id)
        
        except Exception as e:
            print(f"Error logging audit action: {e}")
            return False, str(e)
    
    def get_audit_logs(self, merchant_id=None, filters=None, limit=100):
        """
        Get audit logs with optional filters
        
        Args:
            merchant_id: Filter by merchant ID (optional)
            filters: Dict with optional filters:
                - user_id: Filter by user
                - resource: Filter by resource type
                - resource_id: Filter by specific resource
                - action: Filter by action type
                - start_date: Filter from date
                - end_date: Filter to date
            limit: Maximum number of logs to return
        
        Returns:
            list of audit logs
        """
        try:
            query = {}
            
            if merchant_id:
                query["merchant_id"] = ObjectId(merchant_id)
            
            if filters:
                if filters.get('user_id'):
                    query["user_id"] = ObjectId(filters['user_id'])
                
                if filters.get('resource'):
                    query["resource"] = filters['resource']
                
                if filters.get('resource_id'):
                    query["resource_id"] = ObjectId(filters['resource_id'])
                
                if filters.get('action'):
                    query["action"] = filters['action']
                
                # Date range filter
                if filters.get('start_date') or filters.get('end_date'):
                    date_query = {}
                    
                    if filters.get('start_date'):
                        date_query['$gte'] = filters['start_date']
                    
                    if filters.get('end_date'):
                        date_query['$lte'] = filters['end_date']
                    
                    if date_query:
                        query['timestamp'] = date_query
            
            # Get logs sorted by timestamp (newest first)
            logs = list(self.collection.find(query).sort("timestamp", -1).limit(limit))
            
            # Convert to list of dicts
            result = []
            for log in logs:
                log_dict = {
                    "id": str(log["_id"]),
                    "merchant_id": str(log["merchant_id"]) if log.get("merchant_id") else None,
                    "user_id": str(log["user_id"]),
                    "user_name": log["user_name"],
                    "action": log["action"],
                    "resource": log["resource"],
                    "resource_id": str(log["resource_id"]),
                    "changes": log.get("changes", {}),
                    "ip_address": log.get("ip_address"),
                    "user_agent": log.get("user_agent"),
                    "timestamp": log["timestamp"].isoformat()
                }
                result.append(log_dict)
            
            return result
        
        except Exception as e:
            print(f"Error getting audit logs: {e}")
            return []
    
    def get_resource_audit_trail(self, resource, resource_id, limit=50):
        """
        Get complete audit trail for a specific resource
        
        Args:
            resource: Resource type
            resource_id: Resource ID
            limit: Maximum number of logs
        
        Returns:
            list of audit logs for the resource
        """
        try:
            logs = list(
                self.collection.find({
                    "resource": resource,
                    "resource_id": ObjectId(resource_id)
                }).sort("timestamp", -1).limit(limit)
            )
            
            result = []
            for log in logs:
                log_dict = {
                    "id": str(log["_id"]),
                    "user_name": log["user_name"],
                    "action": log["action"],
                    "changes": log.get("changes", {}),
                    "timestamp": log["timestamp"].isoformat()
                }
                result.append(log_dict)
            
            return result
        
        except Exception as e:
            print(f"Error getting resource audit trail: {e}")
            return []
    
    def get_user_activity(self, user_id, limit=100):
        """
        Get all activity by a specific user
        
        Args:
            user_id: User ID
            limit: Maximum number of logs
        
        Returns:
            list of audit logs
        """
        try:
            logs = list(
                self.collection.find({
                    "user_id": ObjectId(user_id)
                }).sort("timestamp", -1).limit(limit)
            )
            
            result = []
            for log in logs:
                log_dict = {
                    "id": str(log["_id"]),
                    "action": log["action"],
                    "resource": log["resource"],
                    "resource_id": str(log["resource_id"]),
                    "timestamp": log["timestamp"].isoformat()
                }
                result.append(log_dict)
            
            return result
        
        except Exception as e:
            print(f"Error getting user activity: {e}")
            return []

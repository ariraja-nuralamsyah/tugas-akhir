from pymongo import MongoClient
from config import Config

# Global MongoDB client
_client = None
_db = None

def get_client():
    """Get MongoDB client instance (singleton)"""
    global _client
    
    if _client is None:
        try:
            _client = MongoClient(Config.MONGODB_URI)
            # Test connection
            _client.admin.command('ping')
            print(f"✓ Connected to MongoDB at {Config.MONGODB_URI}")
        except Exception as e:
            print(f"✗ Failed to connect to MongoDB: {e}")
            raise
    
    return _client

def get_db():
    """Get database instance"""
    global _db
    
    if _db is None:
        client = get_client()
        _db = client[Config.MONGODB_DB_NAME]
        print(f"✓ Using database: {Config.MONGODB_DB_NAME}")
    
    return _db

def close_connection():
    """Close MongoDB connection"""
    global _client, _db
    
    if _client is not None:
        _client.close()
        _client = None
        _db = None
        print("✓ MongoDB connection closed")

# Collection helpers
def get_users_collection():
    """Get users collection"""
    db = get_db()
    return db.users

def get_transactions_collection():
    """Get transactions collection"""
    db = get_db()
    return db.transactions

def get_knowledge_base_collection():
    """Get knowledge_base collection"""
    db = get_db()
    return db.knowledge_base

# Initialize indexes
def init_indexes():
    """Initialize database indexes for better performance"""
    try:
        db = get_db()
        
        # Users collection indexes
        db.users.create_index("email", unique=True)
        print("✓ Created index on users.email")
        
        # Transactions collection indexes
        db.transactions.create_index("user_id")
        db.transactions.create_index("date")
        db.transactions.create_index([("user_id", 1), ("date", -1)])
        print("✓ Created indexes on transactions collection")
        
        # Knowledge base collection indexes
        db.knowledge_base.create_index("title")
        db.knowledge_base.create_index("tags")
        print("✓ Created indexes on knowledge_base collection")
        
        return True
    except Exception as e:
        print(f"✗ Failed to create indexes: {e}")
        return False

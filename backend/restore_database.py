"""
Database restore script
Restores database from a backup directory
"""
import os
import sys
from datetime import datetime
from pymongo import MongoClient
from bson import ObjectId
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

def restore_database(backup_dir):
    """Restore database from backup"""
    print("=" * 60)
    print("UMKM Finance - Database Restore Script")
    print("=" * 60)
    print()
    
    # Check if backup directory exists
    if not os.path.exists(backup_dir):
        print(f"❌ Backup directory not found: {backup_dir}")
        return
    
    # Read backup info
    info_path = os.path.join(backup_dir, 'backup_info.json')
    if not os.path.exists(info_path):
        print(f"❌ Backup info file not found: {info_path}")
        return
    
    with open(info_path, 'r', encoding='utf-8') as f:
        backup_info = json.load(f)
    
    print(f"📁 Backup directory: {backup_dir}")
    print(f"📅 Backup date: {backup_info['backup_date']}")
    print(f"📊 Total documents: {backup_info['total_documents']}")
    print()
    
    # Confirm restore
    print("⚠️  WARNING: This will DELETE all current data and restore from backup!")
    response = input("Are you sure you want to continue? (yes/no): ")
    
    if response.lower() != 'yes':
        print("❌ Restore cancelled")
        return
    
    print()
    
    # Connect to database
    print("📡 Connecting to MongoDB...")
    client = MongoClient(Config.MONGODB_URI)
    db_name = Config.MONGODB_DB_NAME
    db = client[db_name]
    print(f"✅ Connected to database: {db_name}")
    print()
    
    print("🔄 Restoring collections...")
    print("-" * 60)
    
    total_restored = 0
    
    for collection_name in backup_info['collections']:
        file_path = os.path.join(backup_dir, f'{collection_name}.json')
        
        if not os.path.exists(file_path):
            print(f"   ⚠️  {collection_name}: backup file not found, skipping")
            continue
        
        # Read backup file
        with open(file_path, 'r', encoding='utf-8') as f:
            documents = json.load(f)
        
        if documents:
            # Convert string IDs back to ObjectId
            for doc in documents:
                if '_id' in doc:
                    doc['_id'] = ObjectId(doc['_id'])
                if 'user_id' in doc and doc['user_id']:
                    doc['user_id'] = ObjectId(doc['user_id'])
                if 'merchant_id' in doc and doc['merchant_id']:
                    doc['merchant_id'] = ObjectId(doc['merchant_id'])
                if 'created_by' in doc and doc['created_by']:
                    doc['created_by'] = ObjectId(doc['created_by'])
                if 'updated_by' in doc and doc['updated_by']:
                    doc['updated_by'] = ObjectId(doc['updated_by'])
            
            # Delete existing data
            collection = db[collection_name]
            collection.delete_many({})
            
            # Insert backup data
            collection.insert_many(documents)
            
            print(f"   ✅ {collection_name}: {len(documents)} documents restored")
            total_restored += len(documents)
        else:
            print(f"   ℹ️  {collection_name}: no documents to restore")
    
    print()
    print("=" * 60)
    print("✅ Restore Complete!")
    print("=" * 60)
    print()
    print(f"📊 Summary:")
    print(f"   • Total documents restored: {total_restored}")
    print(f"   • Collections: {', '.join(backup_info['collections'])}")
    print()
    
    client.close()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python restore_database.py <backup_directory>")
        print()
        print("Example:")
        print("  python restore_database.py backup/backup_20250110_174300")
        sys.exit(1)
    
    backup_dir = sys.argv[1]
    
    try:
        restore_database(backup_dir)
    except Exception as e:
        print()
        print("❌ Error during restore:")
        print(f"   {str(e)}")
        print()
        sys.exit(1)

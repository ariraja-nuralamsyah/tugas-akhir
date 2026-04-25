"""
Database backup script
Creates a backup of the current database before enhancement
"""
import os
import sys
from datetime import datetime
from pymongo import MongoClient
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

def backup_database():
    """Backup database to JSON files"""
    print("=" * 60)
    print("UMKM Finance - Database Backup Script")
    print("=" * 60)
    print()
    
    # Create backup directory
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_dir = f'backup/backup_{timestamp}'
    os.makedirs(backup_dir, exist_ok=True)
    
    print(f"📁 Backup directory: {backup_dir}")
    print()
    
    # Connect to database
    print("📡 Connecting to MongoDB...")
    client = MongoClient(Config.MONGODB_URI)
    db_name = Config.MONGODB_DB_NAME
    db = client[db_name]
    print(f"✅ Connected to database: {db_name}")
    print()
    
    # Collections to backup
    collections = ['users', 'transactions', 'chat_history']
    
    print("💾 Backing up collections...")
    print("-" * 60)
    
    total_documents = 0
    
    for collection_name in collections:
        collection = db[collection_name]
        documents = list(collection.find())
        
        if documents:
            # Convert ObjectId to string for JSON serialization
            for doc in documents:
                if '_id' in doc:
                    doc['_id'] = str(doc['_id'])
                if 'user_id' in doc:
                    doc['user_id'] = str(doc['user_id'])
                if 'merchant_id' in doc and doc['merchant_id']:
                    doc['merchant_id'] = str(doc['merchant_id'])
                if 'created_by' in doc and doc['created_by']:
                    doc['created_by'] = str(doc['created_by'])
                if 'updated_by' in doc and doc['updated_by']:
                    doc['updated_by'] = str(doc['updated_by'])
            
            # Save to JSON file
            file_path = os.path.join(backup_dir, f'{collection_name}.json')
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(documents, f, indent=2, default=str, ensure_ascii=False)
            
            print(f"   ✅ {collection_name}: {len(documents)} documents")
            total_documents += len(documents)
        else:
            print(f"   ℹ️  {collection_name}: 0 documents (empty)")
    
    print()
    
    # Create backup info file
    info = {
        'backup_date': datetime.now().isoformat(),
        'database_name': db_name,
        'total_documents': total_documents,
        'collections': collections
    }
    
    info_path = os.path.join(backup_dir, 'backup_info.json')
    with open(info_path, 'w', encoding='utf-8') as f:
        json.dump(info, f, indent=2)
    
    print("=" * 60)
    print("✅ Backup Complete!")
    print("=" * 60)
    print()
    print(f"📊 Summary:")
    print(f"   • Total documents backed up: {total_documents}")
    print(f"   • Backup location: {backup_dir}")
    print(f"   • Collections: {', '.join(collections)}")
    print()
    print("💡 To restore from this backup, use:")
    print(f"   python restore_database.py {backup_dir}")
    print()
    
    client.close()

if __name__ == '__main__':
    try:
        backup_database()
    except Exception as e:
        print()
        print("❌ Error during backup:")
        print(f"   {str(e)}")
        print()
        sys.exit(1)

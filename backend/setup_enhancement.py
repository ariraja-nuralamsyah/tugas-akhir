"""
Setup script for Enhancement Phase
Creates super admin, first merchant, and migrates existing data
"""
import os
import sys
from datetime import datetime
from pymongo import MongoClient
from bson import ObjectId
import bcrypt

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

def hash_password(password):
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def setup_enhancement():
    """Main setup function"""
    print("=" * 60)
    print("UMKM Finance - Enhancement Setup Script")
    print("=" * 60)
    print()
    
    # Connect to database
    print("📡 Connecting to MongoDB...")
    client = MongoClient(Config.MONGODB_URI)
    db_name = Config.MONGODB_DB_NAME
    db = client[db_name]
    print(f"✅ Connected to database: {db_name}")
    print()
    
    # Step 1: Create Super Admin
    print("👤 Step 1: Creating Super Admin User")
    print("-" * 60)
    
    # Check if super admin already exists
    existing_super_admin = db.users.find_one({'role': 'super_admin'})
    if existing_super_admin:
        print("⚠️  Super admin already exists:")
        print(f"   Email: {existing_super_admin['email']}")
        print(f"   Name: {existing_super_admin['name']}")
        print()
        super_admin_id = existing_super_admin['_id']
    else:
        super_admin_data = {
            'email': 'superadmin@umkm.com',
            'password': hash_password('admin123'),
            'name': 'Super Admin',
            'role': 'super_admin',
            'merchant_id': None,
            'permissions': [
                'merchant:create', 'merchant:read', 'merchant:update', 'merchant:delete',
                'category_default:create', 'category_default:read', 
                'category_default:update', 'category_default:delete',
                'user:manage_roles'
            ],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = db.users.insert_one(super_admin_data)
        super_admin_id = result.inserted_id
        
        print("✅ Super Admin created successfully!")
        print(f"   Email: superadmin@umkm.com")
        print(f"   Password: admin123")
        print(f"   ID: {super_admin_id}")
        print()
    
    # Step 2: Create First Merchant
    print("🏢 Step 2: Creating First Merchant")
    print("-" * 60)
    
    # Check if merchant already exists
    existing_merchant = db.merchants.find_one({'email': 'toko@example.com'})
    if existing_merchant:
        print("⚠️  Merchant already exists:")
        print(f"   Name: {existing_merchant['name']}")
        print(f"   Email: {existing_merchant['email']}")
        print()
        merchant_id = existing_merchant['_id']
    else:
        merchant_data = {
            'name': 'Toko Contoh',
            'email': 'toko@example.com',
            'phone': '081234567890',
            'address': 'Jl. Contoh No. 123, Jakarta',
            'status': 'active',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = db.merchants.insert_one(merchant_data)
        merchant_id = result.inserted_id
        
        print("✅ Merchant created successfully!")
        print(f"   Name: {merchant_data['name']}")
        print(f"   Email: {merchant_data['email']}")
        print(f"   ID: {merchant_id}")
        print()
    
    # Step 3: Update Existing Users
    print("👥 Step 3: Updating Existing Users")
    print("-" * 60)
    
    # Find users without role (existing users)
    users_without_role = list(db.users.find({'role': {'$exists': False}}))
    
    if users_without_role:
        print(f"Found {len(users_without_role)} existing users to update")
        
        for user in users_without_role:
            update_data = {
                'merchant_id': merchant_id,
                'role': 'admin_merchant',
                'permissions': [
                    'category:create', 'category:read', 'category:update', 'category:delete',
                    'category:activate', 'category:deactivate',
                    'transaction:create', 'transaction:read', 
                    'transaction:update', 'transaction:delete',
                    'dashboard:read', 'reports:read', 'user:read'
                ]
            }
            
            db.users.update_one(
                {'_id': user['_id']},
                {'$set': update_data}
            )
            
            print(f"   ✅ Updated user: {user['email']} -> admin_merchant")
        
        print()
    else:
        print("ℹ️  No existing users to update")
        print()
    
    # Step 4: Update Existing Transactions
    print("💰 Step 4: Updating Existing Transactions")
    print("-" * 60)
    
    # Find transactions without merchant_id
    transactions_without_merchant = db.transactions.count_documents({'merchant_id': {'$exists': False}})
    
    if transactions_without_merchant > 0:
        print(f"Found {transactions_without_merchant} transactions to update")
        
        # Get first admin_merchant user for created_by
        admin_user = db.users.find_one({'role': 'admin_merchant', 'merchant_id': merchant_id})
        
        if admin_user:
            update_data = {
                'merchant_id': merchant_id,
                'created_by': admin_user['_id'],
                'created_by_name': admin_user['name'],
                'created_at': datetime.utcnow()
            }
            
            result = db.transactions.update_many(
                {'merchant_id': {'$exists': False}},
                {'$set': update_data}
            )
            
            print(f"   ✅ Updated {result.modified_count} transactions")
            print(f"   Assigned to merchant: {merchant_id}")
            print(f"   Created by: {admin_user['name']}")
        else:
            print("   ⚠️  No admin user found, skipping transaction update")
        
        print()
    else:
        print("ℹ️  No transactions to update")
        print()
    
    # Step 5: Update Chat History
    print("💬 Step 5: Updating Chat History")
    print("-" * 60)
    
    chat_without_merchant = db.chat_history.count_documents({'merchant_id': {'$exists': False}})
    
    if chat_without_merchant > 0:
        print(f"Found {chat_without_merchant} chat messages to update")
        
        result = db.chat_history.update_many(
            {'merchant_id': {'$exists': False}},
            {'$set': {'merchant_id': merchant_id}}
        )
        
        print(f"   ✅ Updated {result.modified_count} chat messages")
        print()
    else:
        print("ℹ️  No chat history to update")
        print()
    
    # Step 6: Create Indexes
    print("📊 Step 6: Creating Database Indexes")
    print("-" * 60)
    
    # Merchants indexes
    try:
        db.merchants.create_index([('status', 1)])
        print("   ✅ Created index: merchants.status")
    except Exception as e:
        print(f"   ⚠️  Index already exists: merchants.status")
    
    try:
        db.merchants.create_index([('email', 1)], unique=True)
        print("   ✅ Created index: merchants.email (unique)")
    except Exception as e:
        print(f"   ⚠️  Index already exists: merchants.email")
    
    # Users indexes
    try:
        db.users.create_index([('merchant_id', 1), ('role', 1)])
        print("   ✅ Created index: users.merchant_id + role")
    except Exception as e:
        print(f"   ⚠️  Index already exists: users.merchant_id + role")
    
    # Transactions indexes
    try:
        db.transactions.create_index([('merchant_id', 1), ('date', -1)])
        print("   ✅ Created index: transactions.merchant_id + date")
    except Exception as e:
        print(f"   ⚠️  Index already exists: transactions.merchant_id + date")
    
    try:
        db.transactions.create_index([('merchant_id', 1), ('type', 1), ('date', -1)])
        print("   ✅ Created index: transactions.merchant_id + type + date")
    except Exception as e:
        print(f"   ⚠️  Index already exists: transactions.merchant_id + type + date")
    
    try:
        db.transactions.create_index([('merchant_id', 1), ('category', 1)])
        print("   ✅ Created index: transactions.merchant_id + category")
    except Exception as e:
        print(f"   ⚠️  Index already exists: transactions.merchant_id + category")
    
    # Chat history indexes
    try:
        db.chat_history.create_index([('merchant_id', 1), ('user_id', 1)])
        print("   ✅ Created index: chat_history.merchant_id + user_id")
    except Exception as e:
        print(f"   ⚠️  Index already exists: chat_history.merchant_id + user_id")
    
    print()
    
    # Summary
    print("=" * 60)
    print("✅ Setup Complete!")
    print("=" * 60)
    print()
    print("📝 Summary:")
    print(f"   • Super Admin: superadmin@umkm.com (password: admin123)")
    print(f"   • Merchant: Toko Contoh (ID: {merchant_id})")
    print(f"   • Updated {len(users_without_role)} existing users")
    print(f"   • Updated {transactions_without_merchant} transactions")
    print(f"   • Updated {chat_without_merchant} chat messages")
    print(f"   • Created database indexes")
    print()
    print("🚀 Ready to start Sprint 1 implementation!")
    print()
    
    client.close()

if __name__ == '__main__':
    try:
        setup_enhancement()
    except Exception as e:
        print()
        print("❌ Error during setup:")
        print(f"   {str(e)}")
        print()
        sys.exit(1)

"""
Generate Dummy Merchants and Assign Users Randomly
===================================================

This script generates dummy merchants and assigns existing users to them randomly.
Useful for testing multi-tenant data isolation.

Usage:
    python generate_dummy_merchants.py
"""

from utils.db import get_db
from utils.merchant_code import generate_merchant_code
from datetime import datetime
from bson import ObjectId
import random

def generate_dummy_merchants():
    """
    Generate 3-5 dummy merchants with merchant codes
    """
    db = get_db()
    merchants = db.merchants
    
    print("=" * 60)
    print("GENERATE DUMMY MERCHANTS")
    print("=" * 60)
    print()
    
    # Merchant data templates
    merchant_templates = [
        {
            "name": "Toko Elektronik Jaya",
            "email": "elektronik.jaya@example.com",
            "phone": "081234567890",
            "address": "Jl. Sudirman No. 123, Jakarta"
        },
        {
            "name": "Warung Makan Sederhana",
            "email": "warung.sederhana@example.com",
            "phone": "081234567891",
            "address": "Jl. Gatot Subroto No. 45, Bandung"
        },
        {
            "name": "Toko Baju Fashion",
            "email": "fashion.store@example.com",
            "phone": "081234567892",
            "address": "Jl. Malioboro No. 78, Yogyakarta"
        },
        {
            "name": "Bengkel Motor Sejahtera",
            "email": "bengkel.sejahtera@example.com",
            "phone": "081234567893",
            "address": "Jl. Ahmad Yani No. 234, Surabaya"
        },
        {
            "name": "Toko Buku Cerdas",
            "email": "toko.buku@example.com",
            "phone": "081234567894",
            "address": "Jl. Diponegoro No. 56, Semarang"
        }
    ]
    
    created_merchants = []
    
    for template in merchant_templates:
        # Check if merchant already exists
        existing = merchants.find_one({'email': template['email']})
        if existing:
            print(f"⚠️  Merchant '{template['name']}' already exists, skipping...")
            created_merchants.append(existing)
            continue
        
        # Generate merchant code
        merchant_code = generate_merchant_code()
        
        # Create merchant document
        merchant_doc = {
            'name': template['name'],
            'email': template['email'],
            'phone': template.get('phone', ''),
            'address': template.get('address', ''),
            'merchant_code': merchant_code,
            'code_generated_at': datetime.utcnow(),
            'status': 'active',
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        # Insert merchant
        result = merchants.insert_one(merchant_doc)
        merchant_doc['_id'] = result.inserted_id
        
        created_merchants.append(merchant_doc)
        
        print(f"✅ Created merchant: {template['name']}")
        print(f"   Code: {merchant_code}")
        print(f"   Email: {template['email']}")
        print()
    
    print(f"Total merchants created/existing: {len(created_merchants)}")
    print()
    
    return created_merchants

def assign_users_to_merchants(merchants):
    """
    Assign existing users to merchants randomly
    """
    db = get_db()
    users = db.users
    transactions = db.transactions
    
    print("=" * 60)
    print("ASSIGN USERS TO MERCHANTS")
    print("=" * 60)
    print()
    
    # Get all users (exclude super_admin)
    all_users = list(users.find({'role': {'$ne': 'super_admin'}}))
    
    if not all_users:
        print("⚠️  No users found to assign")
        return
    
    print(f"Found {len(all_users)} users to assign")
    print()
    
    # Statistics
    updated_users = 0
    updated_transactions = 0
    
    # Assign each user to a random merchant
    for user in all_users:
        user_id = user['_id']
        user_name = user.get('name', 'Unknown')
        old_merchant_id = user.get('merchant_id')
        
        # Pick random merchant
        merchant = random.choice(merchants)
        new_merchant_id = merchant['_id']
        merchant_name = merchant['name']
        
        # Skip if already assigned to this merchant
        if old_merchant_id == new_merchant_id:
            print(f"⏭️  User '{user_name}' already in '{merchant_name}', skipping...")
            continue
        
        # Update user
        users.update_one(
            {'_id': user_id},
            {
                '$set': {
                    'merchant_id': new_merchant_id,
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        # Update user's transactions
        trans_result = transactions.update_many(
            {'user_id': str(user_id)},
            {
                '$set': {
                    'merchant_id': new_merchant_id,
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        updated_users += 1
        updated_transactions += trans_result.modified_count
        
        print(f"✅ Assigned user '{user_name}' to '{merchant_name}'")
        if trans_result.modified_count > 0:
            print(f"   Updated {trans_result.modified_count} transactions")
        print()
    
    print("=" * 60)
    print("ASSIGNMENT SUMMARY")
    print("=" * 60)
    print(f"Users updated: {updated_users}")
    print(f"Transactions updated: {updated_transactions}")
    print()

def verify_assignment():
    """
    Verify merchant assignments
    """
    db = get_db()
    merchants = db.merchants
    users = db.users
    transactions = db.transactions
    
    print("=" * 60)
    print("VERIFICATION")
    print("=" * 60)
    print()
    
    # Get all merchants
    all_merchants = list(merchants.find({'status': 'active'}))
    
    for merchant in all_merchants:
        merchant_id = merchant['_id']
        merchant_name = merchant['name']
        merchant_code = merchant.get('merchant_code', 'N/A')
        
        # Count users
        user_count = users.count_documents({'merchant_id': merchant_id})
        
        # Count transactions
        trans_count = transactions.count_documents({'merchant_id': merchant_id})
        
        print(f"📊 {merchant_name} ({merchant_code})")
        print(f"   Users: {user_count}")
        print(f"   Transactions: {trans_count}")
        print()
    
    # Check for users without merchant
    orphan_users = users.count_documents({
        'merchant_id': {'$exists': False},
        'role': {'$ne': 'super_admin'}
    })
    
    if orphan_users > 0:
        print(f"⚠️  Warning: {orphan_users} users without merchant_id")
    else:
        print("✅ All users have merchant_id")
    
    print()

if __name__ == '__main__':
    print()
    print("╔════════════════════════════════════════════════════════════╗")
    print("║   Generate Dummy Merchants & Assign Users                 ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    
    # Step 1: Generate merchants
    merchants = generate_dummy_merchants()
    
    # Step 2: Assign users
    assign_users_to_merchants(merchants)
    
    # Step 3: Verify
    verify_assignment()
    
    print("✅ Done! You can now test multi-tenant data isolation.")
    print()

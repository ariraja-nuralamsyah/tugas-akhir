"""
Migration Script: Add Merchant Code & User Activation
- Add merchant_code to existing merchants
- Add is_active, activation_status to users
- Set existing users as active
"""
from utils.db import get_db
from utils.merchant_code import generate_merchant_code
from datetime import datetime

def migrate_merchants():
    """Add merchant_code to existing merchants"""
    db = get_db()
    merchants = db.merchants
    
    print("=" * 60)
    print("Migrating Merchants - Adding Merchant Codes")
    print("=" * 60)
    
    # Get all merchants without merchant_code
    merchants_to_update = list(merchants.find({'merchant_code': {'$exists': False}}))
    
    if not merchants_to_update:
        print("✅ All merchants already have merchant codes")
        return
    
    print(f"\n📊 Found {len(merchants_to_update)} merchants to update")
    
    updated_count = 0
    
    for merchant in merchants_to_update:
        try:
            # Generate unique code
            code = generate_merchant_code()
            
            # Update merchant
            merchants.update_one(
                {'_id': merchant['_id']},
                {
                    '$set': {
                        'merchant_code': code,
                        'code_generated_at': datetime.utcnow(),
                        'updated_at': datetime.utcnow()
                    }
                }
            )
            
            print(f"✅ {merchant['name']}: {code}")
            updated_count += 1
            
        except Exception as e:
            print(f"❌ Failed to update {merchant['name']}: {e}")
    
    print(f"\n✅ Updated {updated_count}/{len(merchants_to_update)} merchants")

def migrate_users():
    """Add activation fields to existing users and set them as active"""
    db = get_db()
    users = db.users
    
    print("\n" + "=" * 60)
    print("Migrating Users - Adding Activation Fields")
    print("=" * 60)
    
    # Get all users without is_active field
    users_to_update = list(users.find({'is_active': {'$exists': False}}))
    
    if not users_to_update:
        print("✅ All users already have activation fields")
        return
    
    print(f"\n📊 Found {len(users_to_update)} users to update")
    
    updated_count = 0
    
    for user in users_to_update:
        try:
            # Set existing users as active (they're already in the system)
            users.update_one(
                {'_id': user['_id']},
                {
                    '$set': {
                        'is_active': True,
                        'activation_status': 'approved',
                        'activated_at': datetime.utcnow(),
                        'updated_at': datetime.utcnow()
                    }
                }
            )
            
            print(f"✅ {user['email']}: Set as active")
            updated_count += 1
            
        except Exception as e:
            print(f"❌ Failed to update {user['email']}: {e}")
    
    print(f"\n✅ Updated {updated_count}/{len(users_to_update)} users")

def create_indexes():
    """Create indexes for new fields"""
    db = get_db()
    
    print("\n" + "=" * 60)
    print("Creating Indexes")
    print("=" * 60)
    
    try:
        # Merchant code index (unique)
        db.merchants.create_index('merchant_code', unique=True)
        print("✅ Created unique index on merchants.merchant_code")
        
        # User activation status index
        db.users.create_index('is_active')
        print("✅ Created index on users.is_active")
        
        db.users.create_index('activation_status')
        print("✅ Created index on users.activation_status")
        
    except Exception as e:
        print(f"⚠️  Index creation note: {e}")

def main():
    """Run all migrations"""
    print("\n🚀 Starting Migration: Merchant Activation System")
    print("=" * 60)
    
    try:
        # Step 1: Migrate merchants
        migrate_merchants()
        
        # Step 2: Migrate users
        migrate_users()
        
        # Step 3: Create indexes
        create_indexes()
        
        print("\n" + "=" * 60)
        print("✅ Migration Completed Successfully!")
        print("=" * 60)
        
        # Summary
        db = get_db()
        merchant_count = db.merchants.count_documents({'merchant_code': {'$exists': True}})
        active_user_count = db.users.count_documents({'is_active': True})
        pending_user_count = db.users.count_documents({'is_active': False})
        
        print(f"\n📊 Summary:")
        print(f"   - Merchants with codes: {merchant_count}")
        print(f"   - Active users: {active_user_count}")
        print(f"   - Pending users: {pending_user_count}")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()

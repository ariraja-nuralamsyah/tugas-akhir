"""
Migration Script: Add merchant_id to Existing Transactions
============================================================

This script adds merchant_id to all existing transactions in the database
by looking up the user's merchant_id from the users collection.

IMPORTANT: Run this script ONCE after updating the transaction system to use merchant_id.

Usage:
    python migrate_transactions_merchant_id.py
"""

from utils.db import get_db
from bson import ObjectId
from datetime import datetime

def migrate_transactions():
    """
    Add merchant_id to all existing transactions
    """
    db = get_db()
    transactions = db.transactions
    users = db.users
    
    print("=" * 60)
    print("MIGRATION: Add merchant_id to Existing Transactions")
    print("=" * 60)
    print()
    
    # Get all transactions without merchant_id
    transactions_without_merchant = list(transactions.find({
        'merchant_id': {'$exists': False}
    }))
    
    total_transactions = len(transactions_without_merchant)
    
    if total_transactions == 0:
        print("✅ No transactions need migration. All transactions already have merchant_id.")
        return
    
    print(f"Found {total_transactions} transactions without merchant_id")
    print()
    
    # Statistics
    updated_count = 0
    skipped_count = 0
    error_count = 0
    
    # Process each transaction
    for i, transaction in enumerate(transactions_without_merchant, 1):
        transaction_id = transaction['_id']
        user_id = transaction.get('user_id')
        
        print(f"[{i}/{total_transactions}] Processing transaction {transaction_id}...")
        
        if not user_id:
            print(f"  ⚠️  SKIPPED: No user_id found in transaction")
            skipped_count += 1
            continue
        
        # Find user to get merchant_id
        try:
            user_id_obj = ObjectId(user_id) if isinstance(user_id, str) else user_id
        except Exception as e:
            print(f"  ❌ ERROR: Invalid user_id format: {e}")
            error_count += 1
            continue
        
        user = users.find_one({'_id': user_id_obj})
        
        if not user:
            print(f"  ⚠️  SKIPPED: User not found for user_id {user_id}")
            skipped_count += 1
            continue
        
        merchant_id = user.get('merchant_id')
        
        if not merchant_id:
            print(f"  ⚠️  SKIPPED: User {user_id} has no merchant_id")
            skipped_count += 1
            continue
        
        # Update transaction with merchant_id
        try:
            result = transactions.update_one(
                {'_id': transaction_id},
                {
                    '$set': {
                        'merchant_id': merchant_id,
                        'migrated_at': datetime.utcnow()
                    }
                }
            )
            
            if result.modified_count > 0:
                print(f"  ✅ SUCCESS: Added merchant_id {merchant_id}")
                updated_count += 1
            else:
                print(f"  ⚠️  WARNING: Update returned 0 modified count")
                error_count += 1
        
        except Exception as e:
            print(f"  ❌ ERROR: Failed to update transaction: {e}")
            error_count += 1
    
    # Print summary
    print()
    print("=" * 60)
    print("MIGRATION SUMMARY")
    print("=" * 60)
    print(f"Total transactions processed: {total_transactions}")
    print(f"✅ Successfully updated:      {updated_count}")
    print(f"⚠️  Skipped:                   {skipped_count}")
    print(f"❌ Errors:                    {error_count}")
    print()
    
    if updated_count > 0:
        print("✅ Migration completed successfully!")
        print()
        print("Next steps:")
        print("1. Verify transactions are visible in the app")
        print("2. Test creating new transactions")
        print("3. Test data isolation between merchants")
    else:
        print("⚠️  No transactions were updated. Please check the logs above.")
    
    print()

def verify_migration():
    """
    Verify that all transactions now have merchant_id
    """
    db = get_db()
    transactions = db.transactions
    
    print("=" * 60)
    print("VERIFICATION: Check All Transactions Have merchant_id")
    print("=" * 60)
    print()
    
    # Count total transactions
    total = transactions.count_documents({})
    
    # Count transactions with merchant_id
    with_merchant_id = transactions.count_documents({
        'merchant_id': {'$exists': True}
    })
    
    # Count transactions without merchant_id
    without_merchant_id = transactions.count_documents({
        'merchant_id': {'$exists': False}
    })
    
    print(f"Total transactions:              {total}")
    print(f"✅ With merchant_id:             {with_merchant_id}")
    print(f"❌ Without merchant_id:          {without_merchant_id}")
    print()
    
    if without_merchant_id == 0:
        print("✅ VERIFICATION PASSED: All transactions have merchant_id!")
    else:
        print(f"⚠️  VERIFICATION FAILED: {without_merchant_id} transactions still missing merchant_id")
        print()
        print("Transactions without merchant_id:")
        missing_transactions = transactions.find(
            {'merchant_id': {'$exists': False}},
            {'_id': 1, 'user_id': 1, 'type': 1, 'amount': 1, 'date': 1}
        ).limit(10)
        
        for trans in missing_transactions:
            print(f"  - ID: {trans['_id']}, User: {trans.get('user_id', 'N/A')}, "
                  f"Type: {trans.get('type', 'N/A')}, Amount: {trans.get('amount', 0)}")
    
    print()

def rollback_migration():
    """
    Rollback migration by removing merchant_id from all transactions
    WARNING: Use this only if you need to undo the migration!
    """
    db = get_db()
    transactions = db.transactions
    
    print("=" * 60)
    print("ROLLBACK: Remove merchant_id from All Transactions")
    print("=" * 60)
    print()
    
    confirm = input("⚠️  Are you sure you want to rollback? This will remove all merchant_id fields! (yes/no): ")
    
    if confirm.lower() != 'yes':
        print("Rollback cancelled.")
        return
    
    result = transactions.update_many(
        {'merchant_id': {'$exists': True}},
        {
            '$unset': {
                'merchant_id': '',
                'migrated_at': ''
            }
        }
    )
    
    print(f"✅ Removed merchant_id from {result.modified_count} transactions")
    print()

if __name__ == '__main__':
    import sys
    
    print()
    print("╔════════════════════════════════════════════════════════════╗")
    print("║   Transaction Migration Script - Add merchant_id          ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == 'verify':
            verify_migration()
        elif command == 'rollback':
            rollback_migration()
        else:
            print(f"Unknown command: {command}")
            print()
            print("Available commands:")
            print("  python migrate_transactions_merchant_id.py          - Run migration")
            print("  python migrate_transactions_merchant_id.py verify   - Verify migration")
            print("  python migrate_transactions_merchant_id.py rollback - Rollback migration")
    else:
        # Run migration
        migrate_transactions()
        print()
        
        # Auto-verify after migration
        verify_migration()

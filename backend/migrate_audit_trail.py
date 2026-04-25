"""
Migration Script: Add Audit Trail to Existing Transactions
Adds created_by, created_by_name, created_at, updated_at fields to existing transactions
"""

from datetime import datetime
from bson import ObjectId
from utils.db import get_db

def migrate_audit_trail():
    """Add audit trail fields to existing transactions"""
    
    print("=" * 60)
    print("MIGRATION: Add Audit Trail to Existing Transactions")
    print("=" * 60)
    
    db = get_db()
    transactions_collection = db.transactions
    users_collection = db.users
    
    # Get all transactions without audit fields
    transactions = list(transactions_collection.find({
        "$or": [
            {"created_by": {"$exists": False}},
            {"created_at": {"$exists": False}}
        ]
    }))
    
    print(f"\nFound {len(transactions)} transactions to migrate")
    
    if len(transactions) == 0:
        print("✓ No transactions need migration")
        return
    
    updated_count = 0
    error_count = 0
    
    for trans in transactions:
        try:
            transaction_id = trans["_id"]
            user_id = trans.get("user_id")
            
            # Get user info
            user = users_collection.find_one({"_id": ObjectId(user_id)}) if user_id else None
            user_name = user.get("name", "Unknown User") if user else "Unknown User"
            
            # Prepare update
            update_fields = {}
            
            # Set created_by if not exists
            if "created_by" not in trans:
                update_fields["created_by"] = ObjectId(user_id) if user_id else None
                update_fields["created_by_name"] = user_name
            
            # Set created_at if not exists (use transaction date as fallback)
            if "created_at" not in trans:
                # Use transaction date as created_at
                created_at = trans.get("date", datetime.utcnow())
                update_fields["created_at"] = created_at
            
            # Set updated_at if not exists
            if "updated_at" not in trans:
                update_fields["updated_at"] = trans.get("created_at", trans.get("date", datetime.utcnow()))
            
            # Update transaction
            if update_fields:
                transactions_collection.update_one(
                    {"_id": transaction_id},
                    {"$set": update_fields}
                )
                updated_count += 1
                
                if updated_count % 10 == 0:
                    print(f"  Processed {updated_count} transactions...")
        
        except Exception as e:
            error_count += 1
            print(f"  ✗ Error updating transaction {trans.get('_id')}: {e}")
    
    print(f"\n{'=' * 60}")
    print(f"Migration completed!")
    print(f"  ✓ Updated: {updated_count} transactions")
    if error_count > 0:
        print(f"  ✗ Errors: {error_count} transactions")
    print(f"{'=' * 60}\n")

def verify_migration():
    """Verify that all transactions have audit fields"""
    
    print("\nVerifying migration...")
    
    db = get_db()
    transactions_collection = db.transactions
    
    # Count transactions without audit fields
    missing_created_by = transactions_collection.count_documents({"created_by": {"$exists": False}})
    missing_created_at = transactions_collection.count_documents({"created_at": {"$exists": False}})
    missing_updated_at = transactions_collection.count_documents({"updated_at": {"$exists": False}})
    
    total_transactions = transactions_collection.count_documents({})
    
    print(f"\nTotal transactions: {total_transactions}")
    print(f"Missing created_by: {missing_created_by}")
    print(f"Missing created_at: {missing_created_at}")
    print(f"Missing updated_at: {missing_updated_at}")
    
    if missing_created_by == 0 and missing_created_at == 0 and missing_updated_at == 0:
        print("\n✓ All transactions have audit trail fields!")
    else:
        print("\n✗ Some transactions are still missing audit fields")
    
    # Show sample transaction with audit fields
    sample = transactions_collection.find_one({"created_by": {"$exists": True}})
    if sample:
        print("\nSample transaction with audit fields:")
        print(f"  ID: {sample['_id']}")
        print(f"  Created by: {sample.get('created_by_name', 'N/A')}")
        print(f"  Created at: {sample.get('created_at', 'N/A')}")
        if sample.get('updated_by'):
            print(f"  Updated by: {sample.get('updated_by_name', 'N/A')}")
            print(f"  Updated at: {sample.get('updated_at', 'N/A')}")

if __name__ == "__main__":
    try:
        migrate_audit_trail()
        verify_migration()
    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        import traceback
        traceback.print_exc()

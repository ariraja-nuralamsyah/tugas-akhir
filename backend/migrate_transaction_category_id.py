"""
Migration Script: Add category_id to transactions
This script updates existing transactions to include category_id reference
while maintaining category_name for denormalization
"""

from utils.db import get_db
from bson import ObjectId
from datetime import datetime

def migrate_transaction_category_id():
    """
    Add category_id to all existing transactions
    Strategy: Denormalization (store both ID and name)
    """
    db = get_db()
    transactions = db.transactions
    categories = db.categories
    
    print("=" * 60)
    print("MIGRATION: Add category_id to transactions")
    print("=" * 60)
    
    # Get all transactions
    all_transactions = list(transactions.find({}))
    total_transactions = len(all_transactions)
    
    print(f"\n📊 Found {total_transactions} transactions to migrate")
    
    if total_transactions == 0:
        print("✓ No transactions to migrate")
        return
    
    # Statistics
    updated_count = 0
    skipped_count = 0
    error_count = 0
    category_not_found = []
    
    print("\n🔄 Processing transactions...")
    
    for trans in all_transactions:
        trans_id = trans['_id']
        category_name = trans.get('category')
        trans_type = trans.get('type')
        merchant_id = trans.get('merchant_id')
        
        # Skip if already has category_id
        if trans.get('category_id'):
            skipped_count += 1
            continue
        
        if not category_name or not trans_type:
            print(f"  ⚠️  Transaction {trans_id}: Missing category or type")
            error_count += 1
            continue
        
        # Find matching category
        # Look for default categories OR merchant-specific categories
        category_query = {
            "name": category_name,
            "type": trans_type,
            "$or": [
                {"is_default": True},
                {"merchant_id": merchant_id}
            ]
        }
        
        category = categories.find_one(category_query)
        
        if not category:
            # Try without merchant filter (for old data)
            category = categories.find_one({
                "name": category_name,
                "type": trans_type
            })
        
        if category:
            # Update transaction with category_id
            update_result = transactions.update_one(
                {"_id": trans_id},
                {
                    "$set": {
                        "category_id": category['_id'],
                        "category_name": category_name,  # Keep for denormalization
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            
            if update_result.modified_count > 0:
                updated_count += 1
            else:
                error_count += 1
        else:
            # Category not found - keep as is but log
            category_not_found.append({
                "transaction_id": str(trans_id),
                "category_name": category_name,
                "type": trans_type,
                "merchant_id": str(merchant_id) if merchant_id else None
            })
            error_count += 1
    
    # Print summary
    print("\n" + "=" * 60)
    print("MIGRATION SUMMARY")
    print("=" * 60)
    print(f"Total transactions: {total_transactions}")
    print(f"✓ Updated: {updated_count}")
    print(f"⊘ Skipped (already migrated): {skipped_count}")
    print(f"✗ Errors: {error_count}")
    
    if category_not_found:
        print(f"\n⚠️  Categories not found ({len(category_not_found)}):")
        for item in category_not_found[:10]:  # Show first 10
            print(f"  - Transaction: {item['transaction_id']}")
            print(f"    Category: {item['category_name']} ({item['type']})")
            print(f"    Merchant: {item['merchant_id']}")
        
        if len(category_not_found) > 10:
            print(f"  ... and {len(category_not_found) - 10} more")
    
    print("\n✓ Migration completed!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        migrate_transaction_category_id()
    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        import traceback
        traceback.print_exc()

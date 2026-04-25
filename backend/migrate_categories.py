"""
Migration Script: Migrate Fixed Categories to Database
Converts hardcoded categories in transaction_model.py to database collection
"""

from datetime import datetime
from models.category_model import CategoryModel
from utils.db import get_db

def migrate_categories():
    """
    Migrate existing fixed categories to categories collection as default categories
    """
    print("\n" + "="*60)
    print("MIGRATION: Fixed Categories to Database")
    print("="*60 + "\n")
    
    db = get_db()
    category_model = CategoryModel()
    
    # Check if categories already exist
    existing_count = db.categories.count_documents({})
    if existing_count > 0:
        print(f"⚠️  Categories collection already has {existing_count} documents")
        response = input("Do you want to continue? This will add default categories if they don't exist. (y/n): ")
        if response.lower() != 'y':
            print("❌ Migration cancelled")
            return
    
    # Default Income Categories (from transaction_model.py)
    income_categories = ['Penjualan', 'Investasi', 'Lainnya']
    
    # Default Expense Categories (from transaction_model.py)
    expense_categories = ['Bahan Baku', 'Gaji', 'Sewa', 'Marketing', 'Operasional', 'Lainnya']
    
    created_count = 0
    skipped_count = 0
    
    print("\n📥 Migrating Income Categories...")
    print("-" * 60)
    
    for category_name in income_categories:
        # Check if already exists
        existing = db.categories.find_one({
            "name": category_name,
            "type": "income",
            "is_default": True
        })
        
        if existing:
            print(f"⏭️  Skipped: {category_name} (already exists)")
            skipped_count += 1
            continue
        
        # Create default category
        success, result = category_model.create_category(
            merchant_id=None,  # null for default categories
            user_id=None,
            user_name="System",
            name=category_name,
            category_type="income",
            is_default=True
        )
        
        if success:
            print(f"✅ Created: {category_name}")
            created_count += 1
        else:
            print(f"❌ Failed: {category_name} - {result}")
    
    print("\n📥 Migrating Expense Categories...")
    print("-" * 60)
    
    for category_name in expense_categories:
        # Check if already exists
        existing = db.categories.find_one({
            "name": category_name,
            "type": "expense",
            "is_default": True
        })
        
        if existing:
            print(f"⏭️  Skipped: {category_name} (already exists)")
            skipped_count += 1
            continue
        
        # Create default category
        success, result = category_model.create_category(
            merchant_id=None,  # null for default categories
            user_id=None,
            user_name="System",
            name=category_name,
            category_type="expense",
            is_default=True
        )
        
        if success:
            print(f"✅ Created: {category_name}")
            created_count += 1
        else:
            print(f"❌ Failed: {category_name} - {result}")
    
    print("\n" + "="*60)
    print("MIGRATION SUMMARY")
    print("="*60)
    print(f"✅ Created: {created_count} categories")
    print(f"⏭️  Skipped: {skipped_count} categories (already exist)")
    print(f"📊 Total: {created_count + skipped_count} categories processed")
    
    # Verify migration
    print("\n" + "="*60)
    print("VERIFICATION")
    print("="*60)
    
    total_categories = db.categories.count_documents({})
    default_categories = db.categories.count_documents({"is_default": True})
    income_count = db.categories.count_documents({"type": "income", "is_default": True})
    expense_count = db.categories.count_documents({"type": "expense", "is_default": True})
    
    print(f"📊 Total categories in database: {total_categories}")
    print(f"🔹 Default categories: {default_categories}")
    print(f"   - Income: {income_count}")
    print(f"   - Expense: {expense_count}")
    
    # Check if all transactions have valid categories
    print("\n" + "="*60)
    print("TRANSACTION VALIDATION")
    print("="*60)
    
    transactions = db.transactions.find({})
    transaction_count = 0
    invalid_categories = set()
    
    for trans in transactions:
        transaction_count += 1
        category_name = trans.get('category')
        category_type = trans.get('type')
        
        # Check if category exists in new collection
        category_exists = db.categories.find_one({
            "name": category_name,
            "type": category_type,
            "is_default": True
        })
        
        if not category_exists:
            invalid_categories.add(f"{category_name} ({category_type})")
    
    print(f"📊 Total transactions checked: {transaction_count}")
    
    if invalid_categories:
        print(f"⚠️  Found {len(invalid_categories)} invalid categories:")
        for cat in invalid_categories:
            print(f"   - {cat}")
        print("\n⚠️  WARNING: Some transactions use categories not in the new system!")
        print("   You may need to create these categories or update the transactions.")
    else:
        print("✅ All transactions use valid categories!")
    
    print("\n" + "="*60)
    print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
    print("="*60 + "\n")
    
    # Display all default categories
    print("📋 Default Categories Created:")
    print("-" * 60)
    
    all_categories = category_model.get_categories(merchant_id=None, include_inactive=True)
    
    print("\n💰 Income Categories:")
    for cat in all_categories:
        if cat['type'] == 'income':
            status = "✅ Active" if cat['is_active'] else "❌ Inactive"
            print(f"   - {cat['name']} ({status})")
    
    print("\n💸 Expense Categories:")
    for cat in all_categories:
        if cat['type'] == 'expense':
            status = "✅ Active" if cat['is_active'] else "❌ Inactive"
            print(f"   - {cat['name']} ({status})")
    
    print("\n✨ Migration complete! Categories are now stored in database.")
    print("   Next steps:")
    print("   1. Update finance_service.py to use database categories")
    print("   2. Create category_service.py for category management")
    print("   3. Create category_routes.py for API endpoints")
    print("   4. Update frontend to load categories from API\n")

if __name__ == "__main__":
    try:
        migrate_categories()
    except Exception as e:
        print(f"\n❌ Migration failed: {str(e)}")
        import traceback
        traceback.print_exc()

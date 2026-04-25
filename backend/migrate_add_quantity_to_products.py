"""
Migration Script: Add quantity fields to existing products
Run this once to update all existing products with default quantity values
"""

from utils.db import get_db
from datetime import datetime

def migrate_products():
    """Add quantity, track_quantity, and low_stock_threshold to existing products"""
    db = get_db()
    
    print("Starting migration: Add quantity fields to products...")
    
    # Get all products
    products = list(db.products.find({}))
    
    print(f"Found {len(products)} products to migrate")
    
    updated_count = 0
    skipped_count = 0
    
    for product in products:
        # Check if product already has quantity field
        if 'quantity' in product:
            print(f"  Skipping {product['name']} - already has quantity field")
            skipped_count += 1
            continue
        
        # Update product with default values
        result = db.products.update_one(
            {'_id': product['_id']},
            {
                '$set': {
                    'quantity': 0,  # Default: 0 stock
                    'track_quantity': True,  # Default: track stock
                    'low_stock_threshold': 5,  # Default: warn when <= 5
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        if result.modified_count > 0:
            print(f"  ✓ Updated {product['name']}")
            updated_count += 1
        else:
            print(f"  ✗ Failed to update {product['name']}")
    
    print("\n" + "="*50)
    print("Migration completed!")
    print(f"  Updated: {updated_count} products")
    print(f"  Skipped: {skipped_count} products")
    print(f"  Total: {len(products)} products")
    print("="*50)
    
    return updated_count, skipped_count

if __name__ == '__main__':
    try:
        updated, skipped = migrate_products()
        print("\n✓ Migration successful!")
        print("\nNext steps:")
        print("1. Review products in the admin panel")
        print("2. Update quantity values for each product")
        print("3. Test POS checkout with stock validation")
    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        import traceback
        traceback.print_exc()

"""
Generate Dummy Products and Sales Data
Creates realistic dummy data for products, manual transactions, and POS transactions
"""

import os
import sys
from datetime import datetime, timedelta
from bson import ObjectId
import random

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.db import get_db

# Configuration
MERCHANT_ID = "6911e1092664a38ccb716c9d"
USER_EMAIL = "dummy@umkm.com"

# Date range: 2 months back
END_DATE = datetime.now()
START_DATE = END_DATE - timedelta(days=60)

def get_user_info():
    """Get user information from database"""
    db = get_db()
    user = db.users.find_one({'email': USER_EMAIL})
    
    if not user:
        print(f"❌ Error: User {USER_EMAIL} not found!")
        sys.exit(1)
    
    return {
        'user_id': str(user['_id']),
        'user_name': user['name']
    }

def random_date(start, end):
    """Generate random datetime between start and end"""
    delta = end - start
    random_days = random.randint(0, delta.days)
    random_seconds = random.randint(0, 86400)  # 0-24 hours in seconds
    return start + timedelta(days=random_days, seconds=random_seconds)

def generate_products(user_info):
    """Generate 15 products for toko kelontong"""
    db = get_db()
    
    products_data = [
        # Makanan Pokok (5 produk)
        {'name': 'Beras Premium 5kg', 'price': 75000},
        {'name': 'Minyak Goreng 2L', 'price': 35000},
        {'name': 'Gula Pasir 1kg', 'price': 15000},
        {'name': 'Tepung Terigu 1kg', 'price': 12000},
        {'name': 'Telur Ayam 1kg', 'price': 28000},
        
        # Minuman (4 produk)
        {'name': 'Air Mineral 600ml', 'price': 3000},
        {'name': 'Teh Botol', 'price': 5000},
        {'name': 'Kopi Sachet', 'price': 2000},
        {'name': 'Susu UHT 1L', 'price': 18000},
        
        # Snack & Makanan Ringan (3 produk)
        {'name': 'Mie Instan', 'price': 3500},
        {'name': 'Keripik Kentang', 'price': 8000},
        {'name': 'Biskuit Kaleng', 'price': 25000},
        
        # Kebutuhan Rumah Tangga (3 produk)
        {'name': 'Sabun Cuci Piring', 'price': 12000},
        {'name': 'Detergen 1kg', 'price': 20000},
        {'name': 'Sabun Mandi', 'price': 5000},
    ]
    
    products = []
    for product_data in products_data:
        product = {
            'merchant_id': ObjectId(MERCHANT_ID),
            'name': product_data['name'],
            'image': '',  # No image for simplicity
            'price': float(product_data['price']),
            'is_active': True,
            'created_by': ObjectId(user_info['user_id']),
            'created_by_name': user_info['user_name'],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        products.append(product)
    
    # Insert products
    result = db.products.insert_many(products)
    
    # Return products with IDs
    for i, product_id in enumerate(result.inserted_ids):
        products[i]['_id'] = product_id
    
    print(f"✅ Created {len(products)} products")
    return products

def generate_manual_transactions(user_info):
    """Generate 30 manual transactions (10 income, 20 expense)"""
    db = get_db()
    
    # Income transactions (10)
    income_data = [
        {'category': 'Penjualan', 'amount': 5000000, 'desc': 'Penjualan grosir bulanan'},
        {'category': 'Penjualan', 'amount': 3500000, 'desc': 'Penjualan eceran'},
        {'category': 'Penjualan', 'amount': 2800000, 'desc': 'Penjualan online'},
        {'category': 'Penjualan', 'amount': 4200000, 'desc': 'Penjualan ke warung'},
        {'category': 'Penjualan', 'amount': 1500000, 'desc': 'Penjualan catering'},
        {'category': 'Investasi', 'amount': 10000000, 'desc': 'Modal tambahan dari investor'},
        {'category': 'Penjualan', 'amount': 2100000, 'desc': 'Penjualan paket hemat'},
        {'category': 'Penjualan', 'amount': 3300000, 'desc': 'Penjualan grosir mingguan'},
        {'category': 'Lainnya', 'amount': 500000, 'desc': 'Bonus dari supplier'},
        {'category': 'Penjualan', 'amount': 1800000, 'desc': 'Penjualan event'},
    ]
    
    # Expense transactions (20)
    expense_data = [
        {'category': 'Bahan Baku', 'amount': 8000000, 'desc': 'Restok barang bulanan'},
        {'category': 'Gaji', 'amount': 3000000, 'desc': 'Gaji karyawan bulan ini'},
        {'category': 'Operasional', 'amount': 500000, 'desc': 'Biaya transportasi'},
        {'category': 'Utilitas', 'amount': 800000, 'desc': 'Listrik dan air'},
        {'category': 'Bahan Baku', 'amount': 5500000, 'desc': 'Restok barang mingguan'},
        {'category': 'Operasional', 'amount': 300000, 'desc': 'Biaya kebersihan'},
        {'category': 'Marketing', 'amount': 1000000, 'desc': 'Iklan media sosial'},
        {'category': 'Bahan Baku', 'amount': 4200000, 'desc': 'Pembelian stok baru'},
        {'category': 'Operasional', 'amount': 250000, 'desc': 'Biaya administrasi'},
        {'category': 'Utilitas', 'amount': 600000, 'desc': 'Internet dan telepon'},
        {'category': 'Gaji', 'amount': 3000000, 'desc': 'Gaji karyawan bulan lalu'},
        {'category': 'Bahan Baku', 'amount': 6800000, 'desc': 'Restok barang dari distributor'},
        {'category': 'Operasional', 'amount': 400000, 'desc': 'Perbaikan peralatan'},
        {'category': 'Marketing', 'amount': 750000, 'desc': 'Promosi produk baru'},
        {'category': 'Bahan Baku', 'amount': 3500000, 'desc': 'Pembelian barang urgent'},
        {'category': 'Utilitas', 'amount': 700000, 'desc': 'Listrik bulan lalu'},
        {'category': 'Operasional', 'amount': 350000, 'desc': 'Biaya pengiriman'},
        {'category': 'Bahan Baku', 'amount': 4800000, 'desc': 'Restok barang fast moving'},
        {'category': 'Operasional', 'amount': 200000, 'desc': 'Biaya parkir dan tol'},
        {'category': 'Lainnya', 'amount': 150000, 'desc': 'Biaya tak terduga'},
    ]
    
    transactions = []
    
    # Create income transactions
    for data in income_data:
        transaction = {
            'merchant_id': ObjectId(MERCHANT_ID),
            'user_id': ObjectId(user_info['user_id']),
            'type': 'income',
            'category': data['category'],
            'amount': float(data['amount']),
            'description': data['desc'],
            'date': random_date(START_DATE, END_DATE),
            'created_by': ObjectId(user_info['user_id']),
            'created_by_name': user_info['user_name'],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        transactions.append(transaction)
    
    # Create expense transactions
    for data in expense_data:
        transaction = {
            'merchant_id': ObjectId(MERCHANT_ID),
            'user_id': ObjectId(user_info['user_id']),
            'type': 'expense',
            'category': data['category'],
            'amount': float(data['amount']),
            'description': data['desc'],
            'date': random_date(START_DATE, END_DATE),
            'created_by': ObjectId(user_info['user_id']),
            'created_by_name': user_info['user_name'],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        transactions.append(transaction)
    
    # Insert transactions
    result = db.transactions.insert_many(transactions)
    
    print(f"✅ Created {len(income_data)} income transactions")
    print(f"✅ Created {len(expense_data)} expense transactions")
    
    return len(transactions)

def generate_pos_transactions(user_info, products):
    """Generate 20 POS transactions with details"""
    db = get_db()
    
    pos_count = 0
    details_count = 0
    total_amount = 0
    
    for i in range(20):
        # Random date
        transaction_date = random_date(START_DATE, END_DATE)
        
        # Pick 2-5 random products
        num_products = random.randint(2, 5)
        selected_products = random.sample(products, num_products)
        
        # Calculate total amount
        details = []
        transaction_total = 0
        
        for product in selected_products:
            quantity = random.randint(1, 10)
            subtotal = product['price'] * quantity
            transaction_total += subtotal
            
            details.append({
                'product_id': product['_id'],
                'product_name': product['name'],
                'product_price': product['price'],
                'quantity': quantity,
                'subtotal': subtotal
            })
        
        # Create transaction (no has_details flag needed - will be detected from transaction_details)
        transaction = {
            'merchant_id': ObjectId(MERCHANT_ID),
            'user_id': ObjectId(user_info['user_id']),
            'type': 'income',
            'category': 'Penjualan',
            'amount': float(transaction_total),
            'description': f"Penjualan POS - {num_products} item",
            'date': transaction_date,
            'created_by': ObjectId(user_info['user_id']),
            'created_by_name': user_info['user_name'],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        # Insert transaction
        result = db.transactions.insert_one(transaction)
        transaction_id = result.inserted_id
        
        # Create transaction details
        detail_docs = []
        for detail in details:
            detail_doc = {
                'transaction_id': transaction_id,
                'product_id': detail['product_id'],
                'product_name': detail['product_name'],
                'product_price': detail['product_price'],
                'quantity': detail['quantity'],
                'subtotal': detail['subtotal'],
                'created_at': datetime.utcnow()
            }
            detail_docs.append(detail_doc)
        
        # Insert details
        db.transaction_details.insert_many(detail_docs)
        
        pos_count += 1
        details_count += len(detail_docs)
        total_amount += transaction_total
    
    print(f"✅ Created {pos_count} POS transactions")
    print(f"✅ Created {details_count} transaction details")
    print(f"💰 Total POS amount: Rp {total_amount:,.0f}")
    
    return pos_count

def print_summary(products_count, manual_count, pos_count):
    """Print summary report"""
    print("\n" + "="*60)
    print("📊 SUMMARY REPORT")
    print("="*60)
    print(f"Merchant ID    : {MERCHANT_ID}")
    print(f"User Email     : {USER_EMAIL}")
    print(f"Date Range     : {START_DATE.strftime('%d/%m/%Y')} - {END_DATE.strftime('%d/%m/%Y')}")
    print("-"*60)
    print(f"Products       : {products_count} items")
    print(f"Manual Trans   : {manual_count} transactions")
    print(f"  - Income     : 10 transactions")
    print(f"  - Expense    : 20 transactions")
    print(f"POS Trans      : {pos_count} transactions")
    print(f"Total Trans    : {manual_count + pos_count} transactions")
    print("="*60)
    print("\n✅ All dummy data generated successfully!")
    print("\n📝 Next steps:")
    print("1. Login as dummy@umkm.com")
    print("2. Check 'List Product' menu → 15 products")
    print("3. Check 'Transaksi' menu → 50 transactions")
    print("4. Check 'Kasir/POS' menu → products available")
    print("="*60)

def main():
    """Main function"""
    print("\n" + "="*60)
    print("🚀 GENERATE DUMMY PRODUCTS & SALES DATA")
    print("="*60)
    
    try:
        # Get user info
        print("\n1️⃣ Getting user information...")
        user_info = get_user_info()
        print(f"✅ User found: {user_info['user_name']} ({USER_EMAIL})")
        
        # Generate products
        print("\n2️⃣ Generating products...")
        products = generate_products(user_info)
        
        # Generate manual transactions
        print("\n3️⃣ Generating manual transactions...")
        manual_count = generate_manual_transactions(user_info)
        
        # Generate POS transactions
        print("\n4️⃣ Generating POS transactions...")
        pos_count = generate_pos_transactions(user_info, products)
        
        # Print summary
        print_summary(len(products), manual_count, pos_count)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

"""
Dummy Data Generator for Finance Management System
Generates realistic transaction data for testing
"""

import requests
import random
from datetime import datetime, timedelta
import json

# Configuration
BASE_URL = "http://localhost:5000/api"
USER_EMAIL = "dummy@umkm.com"
USER_PASSWORD = "Password123"
USER_NAME = "UMKM Test User"

# Categories
INCOME_CATEGORIES = ['Penjualan', 'Investasi', 'Lainnya']
EXPENSE_CATEGORIES = ['Bahan Baku', 'Gaji', 'Sewa', 'Marketing', 'Operasional', 'Lainnya']

# Amount ranges (in Rupiah)
AMOUNT_RANGES = {
    'Penjualan': (500000, 5000000),
    'Investasi': (1000000, 10000000),
    'Lainnya': (100000, 2000000),
    'Bahan Baku': (200000, 3000000),
    'Gaji': (1000000, 5000000),
    'Sewa': (500000, 2000000),
    'Marketing': (100000, 1000000),
    'Operasional': (50000, 500000),
}

# Descriptions
DESCRIPTIONS = {
    'Penjualan': [
        'Penjualan produk A',
        'Penjualan produk B',
        'Penjualan grosir',
        'Penjualan retail',
        'Penjualan online',
        'Penjualan ke toko',
        'Penjualan ekspor',
        'Penjualan pre-order'
    ],
    'Investasi': [
        'Investasi modal usaha',
        'Investasi peralatan',
        'Investasi pengembangan',
        'Dana investor',
        'Modal tambahan'
    ],
    'Lainnya': [
        'Pendapatan lain-lain',
        'Bonus',
        'Cashback',
        'Refund'
    ],
    'Bahan Baku': [
        'Pembelian bahan baku utama',
        'Pembelian bahan pendukung',
        'Stok bahan baku',
        'Bahan baku impor',
        'Bahan baku lokal'
    ],
    'Gaji': [
        'Gaji karyawan bulan ini',
        'Gaji staff produksi',
        'Gaji staff marketing',
        'Gaji staff admin',
        'Bonus karyawan'
    ],
    'Sewa': [
        'Sewa tempat usaha',
        'Sewa gudang',
        'Sewa kendaraan',
        'Sewa peralatan'
    ],
    'Marketing': [
        'Iklan online',
        'Promosi media sosial',
        'Biaya marketing',
        'Cetak brosur',
        'Event promosi'
    ],
    'Operasional': [
        'Listrik dan air',
        'Internet',
        'Telepon',
        'Transportasi',
        'Perlengkapan kantor',
        'Maintenance'
    ]
}

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(text)
    print("=" * 60)

def print_success(text):
    """Print success message"""
    print(f"✓ {text}")

def print_error(text):
    """Print error message"""
    print(f"✗ {text}")

def print_info(text):
    """Print info message"""
    print(f"→ {text}")

def register_user():
    """Register a new user"""
    print_info(f"Registering user: {USER_EMAIL}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json={
                "email": USER_EMAIL,
                "password": USER_PASSWORD,
                "name": USER_NAME
            }
        )
        
        if response.status_code == 201:
            print_success("User registered successfully")
            return True
        elif response.status_code == 400 and "sudah terdaftar" in response.json().get('message', ''):
            print_info("User already exists")
            return True
        else:
            print_error(f"Registration failed: {response.json().get('message', 'Unknown error')}")
            return False
    
    except Exception as e:
        print_error(f"Registration error: {str(e)}")
        return False

def login_user():
    """Login and get JWT token"""
    print_info("Logging in...")
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={
                "email": USER_EMAIL,
                "password": USER_PASSWORD
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('token')
            print_success("Login successful")
            return token
        else:
            print_error(f"Login failed: {response.json().get('message', 'Unknown error')}")
            return None
    
    except Exception as e:
        print_error(f"Login error: {str(e)}")
        return None

def generate_random_date(start_date, end_date):
    """Generate random datetime between start and end date"""
    time_delta = end_date - start_date
    random_days = random.randint(0, time_delta.days)
    random_seconds = random.randint(0, 86400)  # seconds in a day
    
    random_date = start_date + timedelta(days=random_days, seconds=random_seconds)
    
    # Prefer weekdays (80% chance)
    if random_date.weekday() >= 5 and random.random() > 0.2:
        # If weekend, move to nearest weekday
        if random_date.weekday() == 5:  # Saturday
            random_date -= timedelta(days=1)
        else:  # Sunday
            random_date += timedelta(days=1)
    
    return random_date

def generate_transaction(token, transaction_type, category):
    """Generate a single transaction"""
    # Get amount range
    min_amount, max_amount = AMOUNT_RANGES.get(category, (100000, 1000000))
    amount = random.randint(min_amount, max_amount)
    
    # Get random description
    descriptions = DESCRIPTIONS.get(category, ['Transaksi ' + category])
    description = random.choice(descriptions)
    
    # Generate random date (last 3 months)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)
    transaction_date = generate_random_date(start_date, end_date)
    
    # Create transaction
    try:
        response = requests.post(
            f"{BASE_URL}/finance/transactions",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "type": transaction_type,
                "amount": amount,
                "category": category,
                "date": transaction_date.isoformat(),
                "description": description
            }
        )
        
        if response.status_code == 201:
            return True, amount
        else:
            return False, 0
    
    except Exception as e:
        return False, 0

def generate_dummy_data(token, num_transactions=40):
    """Generate multiple dummy transactions"""
    print_header("Generating Dummy Transactions")
    print_info(f"Target: {num_transactions} transactions")
    print_info("Date range: Last 3 months")
    print()
    
    success_count = 0
    total_income = 0
    total_expense = 0
    
    # Generate transactions (40% income, 60% expense)
    income_count = int(num_transactions * 0.4)
    expense_count = num_transactions - income_count
    
    # Generate income transactions
    print_info(f"Creating {income_count} income transactions...")
    for i in range(income_count):
        category = random.choice(INCOME_CATEGORIES)
        success, amount = generate_transaction(token, 'income', category)
        
        if success:
            success_count += 1
            total_income += amount
            print(f"  [{i+1}/{income_count}] ✓ Income: {category} - Rp {amount:,}")
        else:
            print(f"  [{i+1}/{income_count}] ✗ Failed")
    
    print()
    
    # Generate expense transactions
    print_info(f"Creating {expense_count} expense transactions...")
    for i in range(expense_count):
        category = random.choice(EXPENSE_CATEGORIES)
        success, amount = generate_transaction(token, 'expense', category)
        
        if success:
            success_count += 1
            total_expense += amount
            print(f"  [{i+1}/{expense_count}] ✓ Expense: {category} - Rp {amount:,}")
        else:
            print(f"  [{i+1}/{expense_count}] ✗ Failed")
    
    return success_count, total_income, total_expense

def get_summary(token):
    """Get financial summary"""
    try:
        response = requests.get(
            f"{BASE_URL}/finance/summary",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            return response.json().get('summary')
        else:
            return None
    
    except Exception as e:
        return None

def main():
    """Main function"""
    print_header("UMKM Finance - Dummy Data Generator")
    print_info("This script will generate realistic transaction data")
    print_info(f"Server: {BASE_URL}")
    print()
    
    # Step 1: Register user
    print_header("Step 1: User Registration")
    if not register_user():
        print_error("Failed to register user. Exiting.")
        return
    
    # Step 2: Login
    print_header("Step 2: User Login")
    token = login_user()
    if not token:
        print_error("Failed to login. Exiting.")
        return
    
    # Step 3: Generate transactions
    success_count, total_income, total_expense = generate_dummy_data(token, num_transactions=40)
    
    # Step 4: Show summary
    print_header("Summary Report")
    print_success(f"Successfully created {success_count} transactions")
    print()
    print(f"Total Income:  Rp {total_income:,}")
    print(f"Total Expense: Rp {total_expense:,}")
    print(f"Balance:       Rp {(total_income - total_expense):,}")
    print()
    
    # Get detailed summary from API
    print_info("Fetching detailed summary from API...")
    summary = get_summary(token)
    
    if summary:
        print()
        print("Income by Category:")
        for category, amount in summary.get('income_by_category', {}).items():
            print(f"  - {category}: Rp {amount:,}")
        
        print()
        print("Expense by Category:")
        for category, amount in summary.get('expense_by_category', {}).items():
            print(f"  - {category}: Rp {amount:,}")
    
    print_header("Done!")
    print_success("Dummy data generation completed")
    print_info("You can now test the Finance Management API")
    print_info("Login credentials:")
    print(f"  Email: {USER_EMAIL}")
    print(f"  Password: {USER_PASSWORD}")
    print()

if __name__ == "__main__":
    main()

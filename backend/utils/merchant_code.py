"""
Merchant Code Generator
Generates unique merchant codes for merchant identification
"""
import random
import string
from utils.db import get_db

def generate_merchant_code():
    """
    Generate unique merchant code
    Format: MRC-XXXX (8 characters total)
    Example: MRC-A1B2, MRC-X9Y3
    
    Returns:
        str: Unique merchant code
    """
    db = get_db()
    merchants = db.merchants
    
    max_attempts = 100
    attempts = 0
    
    while attempts < max_attempts:
        # Generate 4 random alphanumeric characters (uppercase)
        random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        code = f"MRC-{random_part}"
        
        # Check if code already exists
        existing = merchants.find_one({'merchant_code': code})
        
        if not existing:
            return code
        
        attempts += 1
    
    # If we couldn't generate unique code after max_attempts, raise error
    raise ValueError("Failed to generate unique merchant code after maximum attempts")

def verify_merchant_code(code):
    """
    Verify if merchant code exists and is valid
    
    Args:
        code (str): Merchant code to verify
        
    Returns:
        tuple: (is_valid, merchant_data or error_message)
    """
    if not code:
        return False, "Kode merchant tidak boleh kosong"
    
    # Validate format
    if not code.startswith('MRC-') or len(code) != 8:
        return False, "Format kode merchant tidak valid. Format: MRC-XXXX"
    
    db = get_db()
    merchants = db.merchants
    
    # Find merchant by code
    merchant = merchants.find_one({'merchant_code': code})
    
    if not merchant:
        return False, "Kode merchant tidak ditemukan"
    
    # Check if merchant is active
    if merchant.get('status') != 'active':
        return False, "Merchant tidak aktif"
    
    # Convert ObjectId to string
    merchant['_id'] = str(merchant['_id'])
    
    return True, merchant

def regenerate_merchant_code(merchant_id):
    """
    Regenerate merchant code for existing merchant
    
    Args:
        merchant_id (str or ObjectId): Merchant ID
        
    Returns:
        tuple: (success, new_code or error_message)
    """
    from bson import ObjectId
    from datetime import datetime
    
    if isinstance(merchant_id, str):
        merchant_id = ObjectId(merchant_id)
    
    db = get_db()
    merchants = db.merchants
    
    # Check if merchant exists
    merchant = merchants.find_one({'_id': merchant_id})
    if not merchant:
        return False, "Merchant tidak ditemukan"
    
    try:
        # Generate new code
        new_code = generate_merchant_code()
        
        # Update merchant
        merchants.update_one(
            {'_id': merchant_id},
            {
                '$set': {
                    'merchant_code': new_code,
                    'code_generated_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        return True, new_code
    
    except Exception as e:
        return False, f"Gagal generate kode baru: {str(e)}"

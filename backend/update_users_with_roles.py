"""
Update Existing Users with Roles and Permissions
This script adds role and permissions to existing users
"""
from utils.db import get_db
from utils.rbac import ROLE_PERMISSIONS
from datetime import datetime

def update_users_with_roles():
    """Update all existing users with default role and permissions"""
    db = get_db()
    users = db.users
    
    print("=" * 60)
    print("Updating Users with Roles and Permissions")
    print("=" * 60)
    
    # Get all users
    all_users = list(users.find({}))
    
    if not all_users:
        print("❌ No users found in database")
        return
    
    print(f"\n📊 Found {len(all_users)} users")
    
    updated_count = 0
    
    for user in all_users:
        email = user.get('email', 'unknown')
        
        # Check if user already has role
        if 'role' in user and user['role']:
            print(f"⏭️  Skipping {email} - already has role: {user['role']}")
            continue
        
        # Determine role based on email or set default
        if 'superadmin' in email.lower():
            role = 'super_admin'
        else:
            # Default to admin_merchant for existing users
            role = 'admin_merchant'
        
        # Get permissions for role
        permissions = ROLE_PERMISSIONS.get(role, [])
        
        # Update user
        result = users.update_one(
            {'_id': user['_id']},
            {
                '$set': {
                    'role': role,
                    'permissions': permissions,
                    'updated_at': datetime.utcnow()
                }
            }
        )
        
        if result.modified_count > 0:
            print(f"✅ Updated {email}")
            print(f"   Role: {role}")
            print(f"   Permissions: {len(permissions)} permissions")
            updated_count += 1
        else:
            print(f"⚠️  Failed to update {email}")
    
    print("\n" + "=" * 60)
    print(f"✅ Update Complete!")
    print(f"   Total users: {len(all_users)}")
    print(f"   Updated: {updated_count}")
    print(f"   Skipped: {len(all_users) - updated_count}")
    print("=" * 60)

if __name__ == '__main__':
    try:
        update_users_with_roles()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

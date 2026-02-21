import os
import django
from django.contrib import admin

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from analytics.admin import CropClaimAdmin, CustomUserAdmin
from analytics.models import CropClaim
from django.contrib.auth.models import User

def verify_admin_config():
    print("--- Verifying Admin Configuration ---")
    
    # 1. Verify CropClaimAdmin
    print("\nChecking CropClaimAdmin...")
    raa = admin.site._registry[CropClaim]
    
    # Check list_display
    expected_display = ['user', 'crop_type', 'image_preview', 'condition', 'claim_status', 'claim_amount', 'created_at']
    if list(raa.list_display) == expected_display:
        print("[PASS] list_display contains all required fields.")
    else:
        print(f"[FAIL] list_display mismatch.\nExpected: {expected_display}\nActual: {list(raa.list_display)}")
        
    # Check readonly_fields
    expected_readonly = ['damage_percentage', 'damage_level', 'confidence_score', 'image_hash', 'claim_amount', 'image_preview_large']
    if list(raa.readonly_fields) == expected_readonly:
        print("[PASS] Critical fields are read-only.")
    else:
        print(f"[FAIL] readonly_fields mismatch.\nExpected: {expected_readonly}\nActual: {list(raa.readonly_fields)}")

    # Check editable fields
    if 'claim_status' in raa.list_filter:
        print("[PASS] Claim Status is filterable.")
    else:
        print("[FAIL] Claim Status not in list_filter.")

    # 2. Verify User Admin
    print("\nChecking CustomUserAdmin...")
    ua = admin.site._registry[User]
    
    if 'get_password_hash' in ua.list_display:
        print("[PASS] User list shows hashed password helper.")
    else:
        print("[FAIL] 'get_password_hash' missing from User list_display.")

    print("\n--- Verification Complete ---")

if __name__ == '__main__':
    verify_admin_config()


import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import io
import random

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth.models import User
from analytics.models import CropClaim, UserProfile
from analytics.ai_logic import calculate_image_hash

def run_verification():
    print("--- Starting Location Exclusivity Verification ---")

    # 1. Setup Users
    user_a, _ = User.objects.get_or_create(username='farmer_loc_a')
    user_b, _ = User.objects.get_or_create(username='farmer_loc_b') # Conflict User (Close)
    user_c, _ = User.objects.get_or_create(username='farmer_loc_c') # Safe User (Far)

    # 2. Setup Profiles (Locations)
    # Location A: 12.9716, 77.5946
    profile_a, _ = UserProfile.objects.get_or_create(user=user_a)
    profile_a.farm_latitude = 12.9716
    profile_a.farm_longitude = 77.5946
    profile_a.save()

    # Location B: Close to A (~15m away) -> 12.9717, 77.5947
    profile_b, _ = UserProfile.objects.get_or_create(user=user_b)
    profile_b.farm_latitude = 12.9717
    profile_b.farm_longitude = 77.5947
    profile_b.save()

    # Location C: Far away -> 13.0000, 77.6000
    profile_c, _ = UserProfile.objects.get_or_create(user=user_c)
    profile_c.farm_latitude = 13.0000
    profile_c.farm_longitude = 77.6000
    profile_c.save()

    print("Users & Locations Setup.")

    # 3. Clean previous claims for these users
    CropClaim.objects.filter(user__in=[user_a, user_b, user_c]).delete()

    # 4. User A Submits Claim (Should Succeed)
    print("\n--- Step 1: User A submits claim ---")
    img_byte_arr = io.BytesIO()
    image = Image.new('RGB', (100, 100), color='blue')
    image.save(img_byte_arr, format='JPEG')
    img_byte_arr.seek(0)
    file_a = SimpleUploadedFile("crop_a.jpg", img_byte_arr.getvalue(), content_type="image/jpeg")

    claim_a = CropClaim(user=user_a, crop_type='wheat', image=file_a)
    claim_a.save()
    # Mock Hash
    claim_a.image_hash = "hash_a"
    claim_a.save()
    print("User A Claim Saved.")

    # 5. User B Submits Claim (Should be BLOCKED)
    # Note: We must verify using the LOGIC, not just saving model (logic is in views.py).
    # Since we can't easily call views from here without request mock, we will REPLICATE the logic check here.
    
    print("\n--- Step 2: User B submits claim (Nearby Location) ---")
    
    # Logic Replication from views.py
    def check_location_conflict(user_profile):
        claimant_ids = CropClaim.objects.exclude(user=user_profile.user).values_list('user_id', flat=True).distinct()
        print(f"Checking against claimants: {list(claimant_ids)}")
        
        from analytics.views import haversine_distance
        
        for claimant_id in claimant_ids:
            other_profile = UserProfile.objects.filter(user_id=claimant_id).first()
            if other_profile and other_profile.farm_latitude and other_profile.farm_longitude:
                dist = haversine_distance(
                    user_profile.farm_latitude, user_profile.farm_longitude,
                    other_profile.farm_latitude, other_profile.farm_longitude
                )
                print(f"Distance to User {claimant_id}: {dist}m")
                if dist < 200:
                    return True, dist
        return False, 0

    is_conflict_b, dist_b = check_location_conflict(profile_b)
    
    if is_conflict_b:
        print(f">>> RESULT: SUCCESS! User B Blocked. Conflict detected at {dist_b:.2f}m")
    else:
        print(">>> RESULT: FAILED! User B was NOT blocked.")

    # 6. User C Submits Claim (Should be ALLOWED)
    print("\n--- Step 3: User C submits claim (Far Location) ---")
    is_conflict_c, dist_c = check_location_conflict(profile_c)

    if is_conflict_c:
        print(f">>> RESULT: FAILED! User C was blocked unexpectedly. Dist: {dist_c}")
    else:
        print(">>> RESULT: SUCCESS! User C Allowed. No conflict.")

    print("\n--- Verification Complete ---")

if __name__ == '__main__':
    run_verification()

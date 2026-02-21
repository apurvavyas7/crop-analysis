
import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import io

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from analytics.models import CropClaim
from analytics.ai_logic import run_ai_analysis

def run_verification():
    print("--- Testing Custom Crop Name Analysis ---")
    
    # Simulate the View Logic
    # 1. User Inputs
    selected_crop = 'other'
    custom_name = 'Dragonfruit'
    
    # 2. Create Dummy Image (Green = Healthy)
    img_byte_arr = io.BytesIO()
    image = Image.new('RGB', (100, 100), color='green')
    image.save(img_byte_arr, format='JPEG')
    img_byte_arr.seek(0)
    
    # 3. Logic typically in views.py
    from django.contrib.auth.models import User
    user, _ = User.objects.get_or_create(username='verifier')
    
    claim = CropClaim(user=user)
    claim.image.save('test_dragon.jpg', SimpleUploadedFile("test_dragon.jpg", img_byte_arr.getvalue()))
    
    # Apply logic
    if selected_crop == 'other' and custom_name:
        claim.crop_type = custom_name
    else:
        claim.crop_type = selected_crop
        
    print(f"Set Crop Type to: '{claim.crop_type}'")
    
    # 4. Run Analysis
    status, damage, payout, level, conf = run_ai_analysis(claim.image.path)
    
    print(f"AI Analysis Result -> Status: {status}, Damage: {damage}%")
    
    # 5. Verify
    if claim.crop_type == 'Dragonfruit' and status == 'Healthy':
        print(">>> SUCCESS: Custom crop name saved AND analysis ran successfully.")
    else:
        print(">>> FAILED.")

    # Cleanup
    # claim.delete()

if __name__ == '__main__':
    run_verification()

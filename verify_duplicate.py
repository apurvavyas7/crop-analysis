
import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import io

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth.models import User
from analytics.models import CropClaim
from analytics.ai_logic import calculate_image_hash

def run_verification():
    print("--- Starting Duplicate Detection Verification ---")

    # 1. Create Dummy Users
    user1, _ = User.objects.get_or_create(username='farmer_a')
    user2, _ = User.objects.get_or_create(username='farmer_b')
    print(f"Users ready: {user1.username}, {user2.username}")

    # 2. Create a Dummy Image
    # Create an image with random noise to ensure a unique hash
    import random
    img_byte_arr = io.BytesIO()
    image = Image.new('RGB', (100, 100))
    pixels = image.load()
    for i in range(100):
        for j in range(100):
            pixels[i,j] = (random.randint(0, 255), 0, 0) # Red noise
    image.save(img_byte_arr, format='JPEG')
    img_byte_arr.seek(0)
    
    # Create a SimpleUploadedFile object
    image_file = SimpleUploadedFile("test_crop.jpg", img_byte_arr.getvalue(), content_type="image/jpeg")

    # 3. Simulate User 1 Uploading
    print(f"\n--- Step 1: {user1.username} uploads 'test_crop.jpg' ---")
    claim1 = CropClaim(
        user=user1,
        crop_type='wheat',
        image=image_file,
        condition='Unknown'
    )
    claim1.save() # This saves the file to disk
    
    # Calculate and save hash (imitating views.py logic)
    img_hash1 = calculate_image_hash(claim1.image.path)
    claim1.image_hash = img_hash1
    claim1.save()
    print(f"Upload Successful! Claim ID: {claim1.id}, Hash: {img_hash1}")

    # 4. Simulate User 2 Uploading the SAME image (content-wise)
    print(f"\n--- Step 2: {user2.username} tries to upload the SAME image ---")
    
    # Create another file object with SAME content
    img_byte_arr.seek(0)
    image_file2 = SimpleUploadedFile("test_crop_duplicate.jpg", img_byte_arr.getvalue(), content_type="image/jpeg")
    
    claim2 = CropClaim(
        user=user2,
        crop_type='rice',
        image=image_file2,
        condition='Unknown'
    )
    claim2.save() # Save to get path
    
    img_hash2 = calculate_image_hash(claim2.image.path)
    print(f"New Image Hash: {img_hash2}")

    # 5. Check for Duplicates
    is_duplicate = CropClaim.objects.filter(image_hash=img_hash2).exclude(id=claim2.id).exists()
    
    if is_duplicate:
        print(">>> RESULT: BLOCKED! Duplicate image detected.")
        print(f"System correctly found that Hash {img_hash2} already exists.")
        # Cleanup
        claim2.delete()
    else:
        print(">>> RESULT: FAILED! Duplicate NOT detected.")
        claim2.image_hash = img_hash2
        claim2.save()

    # 6. Simulate User 1 Uploading "Another Side" (Different Image)
    print(f"\n--- Step 3: {user1.username} uploads 'farm_side_b.jpg' (Different View) ---")
    
    # Create a DIFFERENT image (Green Noise)
    img_byte_arr_b = io.BytesIO()
    image_b = Image.new('RGB', (100, 100))
    pixels_b = image_b.load()
    for i in range(100):
        for j in range(100):
            pixels_b[i,j] = (0, random.randint(0, 255), 0) # Green noise
    image_b.save(img_byte_arr_b, format='JPEG')
    img_byte_arr_b.seek(0)
    
    image_file_b = SimpleUploadedFile("farm_side_b.jpg", img_byte_arr_b.getvalue(), content_type="image/jpeg")
    
    claim3 = CropClaim(
        user=user1,
        crop_type='wheat',
        image=image_file_b,
        condition='Unknown'
    )
    claim3.save()
    
    img_hash3 = calculate_image_hash(claim3.image.path)
    
    # Check for duplicates
    is_duplicate_b = CropClaim.objects.filter(image_hash=img_hash3).exclude(id=claim3.id).exists()
    
    if is_duplicate_b:
        print(f">>> UNEXPECTED: New view blocked! Hash: {img_hash3}")
        claim3.delete()
    else:
        print(f">>> RESULT: SUCCESS! New view accepted. Hash: {img_hash3}")
        print("System correctly allowed a different photo of the farm.")
        claim3.image_hash = img_hash3
        claim3.save()

    # Cleanup User 1's claim for next run
    # claim1.delete() 
    print("\n--- Verification Complete ---")

if __name__ == '__main__':
    run_verification()

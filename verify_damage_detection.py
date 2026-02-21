
import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import io
import random

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from analytics.ai_logic import run_ai_analysis

def create_test_image(color, filename):
    img_byte_arr = io.BytesIO()
    # Create 100x100 image
    image = Image.new('RGB', (100, 100))
    pixels = image.load()
    
    for i in range(100):
        for j in range(100):
            if color == 'green':
                # Mostly Green
                pixels[i,j] = (random.randint(0, 50), random.randint(150, 255), random.randint(0, 50))
            elif color == 'brown':
                # Mostly Brown (Red > Green, Blue Low)
                r = random.randint(100, 160)
                pixels[i,j] = (r, r//2, random.randint(0, 20))
            else:
                pixels[i,j] = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
                
    image.save(img_byte_arr, format='JPEG')
    # Save to disk temporarily so run_ai_analysis can read it
    with open(filename, 'wb') as f:
        f.write(img_byte_arr.getvalue())
    return filename

def run_verification():
    print("--- Starting Damage Detection Logic Verification ---")

    # 1. Test Healthy Image (Green)
    print("\n--- Test 1: Uploading GREEN Image (Exepct: Healthy) ---")
    green_img_path = create_test_image('green', 'temp_green.jpg')
    
    status, damage, payout, level, conf = run_ai_analysis(green_img_path)
    print(f"Result: Status={status}, Damage={damage}%, Level={level}")
    
    if status == 'Healthy' and damage < 10:
        print(">>> SUCCESS: Green image detected as Healthy.")
    else:
        print(f">>> FAILED: Green image detected as {status}.")

    # 2. Test Damaged Image (Brown)
    print("\n--- Test 2: Uploading BROWN Image (Expect: Damaged) ---")
    brown_img_path = create_test_image('brown', 'temp_brown.jpg')
    
    status, damage, payout, level, conf = run_ai_analysis(brown_img_path)
    print(f"Result: Status={status}, Damage={damage}%, Level={level}")
    
    if status != 'Healthy' and damage > 30:
        print(">>> SUCCESS: Brown image detected as Damaged.")
    else:
        print(f">>> FAILED: Brown image detected as {status}.")

    # Cleanup
    if os.path.exists('temp_green.jpg'):
        os.remove('temp_green.jpg')
    if os.path.exists('temp_brown.jpg'):
        os.remove('temp_brown.jpg')

    print("\n--- Verification Complete ---")

if __name__ == '__main__':
    run_verification()

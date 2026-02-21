
import os
import django
from PIL import Image
import io
import random

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from analytics.ai_logic import run_ai_analysis

def create_mixed_image(filename):
    img_byte_arr = io.BytesIO()
    # Create 100x100 image
    image = Image.new('RGB', (100, 100))
    pixels = image.load()
    
    # 50% Green, 50% Brown
    for i in range(100):
        for j in range(100):
            if i < 50:
                # Green Side
                pixels[i,j] = (0, 200, 0)
            else:
                # Brown Side
                pixels[i,j] = (139, 69, 19)
                
    image.save(img_byte_arr, format='JPEG')
    with open(filename, 'wb') as f:
        f.write(img_byte_arr.getvalue())
    return filename

def run_verification():
    print("--- Testing Mixed Color (50% Green, 50% Brown) ---")
    img_path = create_mixed_image('temp_mixed.jpg')
    
    status, damage, payout, level, conf = run_ai_analysis(img_path)
    print(f"Result: Status={status}, Damage={damage}%, Level={level}")
    
    # Current Logic Prediction:
    # Green Ratio = 0.5 -> Fits "if green > 0.4"
    # Result -> Healthy
    # Ideal Result -> "Pest Attack" or "Partial Damage"
    
    if status == 'Healthy':
        print(">>> OBSERVATION: Classified as Healthy (prioritizes Green).")
    else:
        print(f">>> OBSERVATION: Classified as {status}.")

    if os.path.exists('temp_mixed.jpg'):
        os.remove('temp_mixed.jpg')

if __name__ == '__main__':
    run_verification()

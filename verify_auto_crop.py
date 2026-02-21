
import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import io
import random

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from analytics.ai_logic import detect_crop_type

def run_verification():
    print("--- Testing Auto Crop Detection ---")

    test_cases = [
        ('my_wheat_field.jpg', 'wheat'),
        ('rice_paddy_01.jpg', 'rice'),
        ('img_corn_2023.jpg', 'corn'),
        ('unknown_crop.jpg', 'any') 
    ]

    for filename, expected in test_cases:
        detected = detect_crop_type(filename)
        print(f"File: '{filename}' -> Detected: '{detected}'")
        
        if expected != 'any':
            if detected == expected:
                print(">>> SUCCESS")
            else:
                print(f">>> FAILED (Expected {expected})")
        else:
             print(">>> SUCCESS (Random Assignment)")

    print("\n--- Verification Complete ---")

if __name__ == '__main__':
    run_verification()

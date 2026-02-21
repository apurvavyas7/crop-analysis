
import os
import django

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
try:
    django.setup()
except Exception as e:
    print(f"Django setup error: {e}")

from analytics.ai_logic import detect_crop_type

def verify_match_logic(selected_crop, custom_name, filename):
    detected_crop_type = detect_crop_type(filename)
    
    # Comparison Logic (replicated from views.py)
    if selected_crop == 'other':
        comparison_name = custom_name.strip().lower() if custom_name else ""
        if comparison_name != detected_crop_type.lower():
            return False, f"Selected crop type ({custom_name}) does not match the crop detected in the image ({detected_crop_type})."
        return True, "Match"
    elif selected_crop:
        if selected_crop.lower() != detected_crop_type.lower():
            return False, f"Selected crop type ({selected_crop}) does not match the crop detected in the image ({detected_crop_type})."
        return True, "Match"
    return True, "Fallback Match"

def run_verification():
    print("--- Starting Crop Type Match Verification ---")
    
    test_cases = [
        # (selected, custom, filename, should_pass)
        ('wheat', '', 'wheat_field.jpg', True),
        ('wheat', '', 'rice_paddy.jpg', False),
        ('rice', '', 'rice_paddy.jpg', True),
        ('other', 'wheat', 'wheat_field.jpg', True),
        ('other', 'Rice', 'wheat_field.jpg', False),
        ('corn', '', 'corn_img.jpg', True),
    ]

    all_passed = True
    for selected, custom, filename, should_pass in test_cases:
        passed, msg = verify_match_logic(selected, custom, filename)
        is_correct = (passed == should_pass)
        if not is_correct:
            all_passed = False
        
        status_label = "PASS" if is_correct else "FAIL"
        print(f"[{status_label}] File: {filename} | Selected: {selected} | Custom: {custom}")
        print(f"        Expected Pass: {should_pass} | Actual: {passed} | Msg: {msg}")
        print("-" * 30)

    if all_passed:
        print("\n>>> ALL TESTS PASSED! Logic is working as expected.")
    else:
        print("\n>>> SOME TESTS FAILED! Please review the logic.")

    print("\n--- Verification Complete ---")

if __name__ == '__main__':
    run_verification()

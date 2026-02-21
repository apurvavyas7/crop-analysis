
import os
import django
from django.conf import settings

# Configure Django settings manually since we are in a standalone script
if not settings.configured:
    settings.configure(
        INSTALLED_APPS=[
            'django.contrib.admin',
            'django.contrib.auth',
            'django.contrib.contenttypes',
            'analytics',
            'core'
        ],
        BASE_DIR=os.getcwd(),
    )
    django.setup()

from analytics.translations import TRANSLATIONS
from analytics.templatetags.translation_tags import translate

def test_translations():
    print("Testing Translation Logic...")
    
    # Test 1: English (Default)
    assert translate("Wheat", "en") == "Wheat"
    print("PASS: English return value as is.")
    
    # Test 2: Hindi
    assert translate("Wheat", "hi") == "गेहूँ"
    assert translate("Healthy", "hi") == "स्वस्थ"
    print("PASS: Hindi translation correct.")
    
    # Test 3: Gujarati
    assert translate("Wheat", "gu") == "ઘઉં"
    assert translate("Healthy", "gu") == "તંદુરસ્ત"
    print("PASS: Gujarati translation correct.")
    
    # Test 4: Missing Key Fallback
    assert translate("NonExistentKey", "hi") == "NonExistentKey"
    print("PASS: Missing key returns original value.")
    
    # Test 5: Missing Lang Fallback
    assert translate("Wheat", "fr") == "Wheat"
    print("PASS: Missing language returns original value.")

    print("\nAll Translation Tests Passed!")

if __name__ == "__main__":
    test_translations()

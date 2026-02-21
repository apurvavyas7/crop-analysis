from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import CropClaim, UserProfile
from .forms import CropClaimForm
from .ai_logic import run_ai_analysis, calculate_image_hash, is_blurry, is_valid_crop, detect_crop_type
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
import math

def get_decimal_from_dms(dms, ref):
    degrees = dms[0]
    minutes = dms[1]
    seconds = dms[2]
    decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
    if ref in ['S', 'W']:
        decimal = -decimal
    return decimal

def get_gps_coordinates(image_path):
    try:
        img = Image.open(image_path)
        exif_data = img._getexif()
        if not exif_data:
            return None

        gps_info = {}
        for tag, value in exif_data.items():
            decoded = TAGS.get(tag, tag)
            if decoded == "GPSInfo":
                gps_info = value
                break
        
        if not gps_info:
            return None

        lat = get_decimal_from_dms(gps_info[2], gps_info[1])
        lon = get_decimal_from_dms(gps_info[4], gps_info[3])
        return lat, lon
    except Exception as e:
        print(f"GPS Error: {e}")
        return None

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371 * 1000 # Radius of earth in meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c # Distance in meters

# Function to check image metadata for authenticity (STRICT MODE)
def is_real_image(image_file, user_profile=None):
    try:
        # Check 1: Basic EXIF existence (Strict)
        img = Image.open(image_file)
        exif_data = img._getexif()
        has_metadata = False
        if exif_data:
            decoded = {TAGS.get(t, t): v for t, v in exif_data.items()}
            markers = ['Make', 'Model', 'DateTime']
            has_metadata = all(m in decoded for m in markers) # Require ALL markers
        
        if not has_metadata:
            print("STRICT REJECT: No camera metadata found.")
            return "METADATA_MISSING"

        # Check 2: GPS Verification (Strict requirement)
        gps_coords = get_gps_coordinates(image_file)
        if not gps_coords:
             print("STRICT REJECT: No GPS data in image.")
             return "GPS_MISSING"
        
        # Check 3: Distance Check (if profile has location)
        if user_profile and user_profile.farm_latitude and user_profile.farm_longitude:
            img_lat, img_lon = gps_coords
            distance = haversine_distance(user_profile.farm_latitude, user_profile.farm_longitude, img_lat, img_lon)
            print(f"Distance from farm: {distance} meters")
            
            if distance > 1000: # 1km tolerance
                print(f"STRICT REJECT: Image taken {distance}m away from registered farm.")
                return "LOCATION_MISMATCH"

        return "OK"
    except Exception as e:
        print(f"Error checking authenticity: {e}")
        return "ERROR"

@login_required
def login_success(request):
    """
    This view handles the redirect after login based on user role.
    If the user is an admin, they go to the admin panel.
    If the user is a farmer, they go to the upload page.
    """
    print(f"DEBUG: Login Success for User='{request.user.username}'")
    print(f"DEBUG: is_staff={request.user.is_staff}, is_superuser={request.user.is_superuser}")
    
    if request.user.is_staff or request.user.is_superuser:
        print("DEBUG: Redirecting to /admin/")
        return redirect('/admin/')
    print("DEBUG: Redirecting to upload")
    return redirect('upload')

@login_required
def upload_page(request):
    current_lang = request.session.get('lang', 'en')
    from .translations import TRANSLATIONS
    error_message = None
    if request.method == 'POST':
        print("--- CHECKPOINT 1: POST Received ---")
        form = CropClaimForm(request.POST, request.FILES, lang=current_lang)
        
        if form.is_valid():
            print("--- CHECKPOINT 2: Form is Valid ---")
            try:
                uploaded_image = request.FILES.get('image')
                
                # --- DUPLICATE CHECK ---
                # We need to save the file temporarily or process it in memory to get the hash
                # Since we haven't saved the model yet, we can access the file from memory
                # But dHash needs a 'path' or file-like object.
                # Let's save the object first with commit=False, then calculate hash from the file.
                
                claim = form.save(commit=False)
                
                # Manual Crop Selection Logic
                selected_crop = form.cleaned_data.get('crop_type')
                custom_name = form.cleaned_data.get('custom_crop_name')
                
                if selected_crop == 'other' and custom_name:
                     claim.crop_type = custom_name
                elif selected_crop:
                     claim.crop_type = selected_crop
                else:
                    # Fallback to a generic detection if no manual selection (if needed)
                    claim.crop_type = detect_crop_type(uploaded_image.name) # Using name as fallback
                
                claim.user = request.user
                
                # Check Metadata & Location
                try:
                    user_profile = request.user.userprofile
                except UserProfile.DoesNotExist:
                    user_profile = None

                auth_status = is_real_image(uploaded_image, user_profile)
                if auth_status != "OK":
                    print(f"--- INFO: Authenticity Check status: {auth_status} (Proceeding as per Permissive Mode) ---")
                    # We no longer block on this, allowing laptop/USB uploads.
                
                # --- LOCATION EXCLUSIVITY CHECK ---
                # Check if this farm location is already claimed by another user
                if user_profile and user_profile.farm_latitude and user_profile.farm_longitude:
                    # Get all users who have made a claim
                    claimant_ids = CropClaim.objects.exclude(user=request.user).values_list('user_id', flat=True).distinct()
                    
                    for claimant_id in claimant_ids:
                        try:
                            # Efficiently fetch profile values
                            other_profile = UserProfile.objects.filter(user_id=claimant_id).first()
                            
                            if other_profile and other_profile.farm_latitude and other_profile.farm_longitude:
                                dist = haversine_distance(
                                    user_profile.farm_latitude, user_profile.farm_longitude,
                                    other_profile.farm_latitude, other_profile.farm_longitude
                                )
                                
                                if dist < 500: # 500m proximity check for farm overlapping
                                    print(f"--- REJECTED: Location Overlap with user {claimant_id} ---")
                                    error_message = f"This farm location is already claimed by another user (Distance: {int(dist)}m)."
                                    translated_error = TRANSLATIONS.get(current_lang, {}).get(error_message, error_message)
                                    return render(request, 'upload.html', {'form': form, 'error_message': translated_error})
                                    
                        except Exception as e:
                            print(f"Error checking location exclusivity for user {claimant_id}: {e}")
                            continue

                claim.save() # Save to get file path
                print(f"--- CHECKPOINT 4: Claim saved initially (ID: {claim.id}) ---")

                # --- VALIDATION CHECKS ---
                # Check 1: Blurriness
                if is_blurry(claim.image.path):
                    claim.delete()
                    error_message = "Image is too blurry. Please upload a clear photo."
                    translated_error = TRANSLATIONS.get(current_lang, {}).get(error_message, error_message)
                    return render(request, 'upload.html', {'form': form, 'error_message': translated_error})

                # Check 2: Content (Crop vs Non-Crop)
                if not is_valid_crop(claim.image.path):
                    claim.delete()
                    error_message = "Image Rejected: Clear crop photo required. Please take a close-up photo of the crop."
                    translated_error = TRANSLATIONS.get(current_lang, {}).get(error_message, error_message)
                    return render(request, 'upload.html', {'form': form, 'error_message': translated_error})

                # Calculate Hash
                img_hash = calculate_image_hash(claim.image.path)
                
                # Check for existing hash (excluding current claim)
                existing_duplicate = CropClaim.objects.filter(image_hash=img_hash).exclude(id=claim.id).exists()
                
                if existing_duplicate:
                    print("--- DUPLICATE DETECTED ---")
                    claim.delete() # Remove the duplicate entry
                    error_message = "This image has already been uploaded by you or another user. Please upload a unique image."
                else:
                    claim.image_hash = img_hash
                    
                    # AI Analysis
                    status, score, payout, d_level, conf = run_ai_analysis(claim.image.path)
                    claim.condition = status
                    claim.damage_percentage = score
                    claim.claim_amount = payout
                    claim.damage_level = d_level
                    claim.confidence_score = conf
                    
                    claim.save()
                    print("--- CHECKPOINT 5: AI Logic Success. Rendering Result... ---")

                    # Extract Real Date from EXIF
                    image_date = "Unknown"
                    try:
                        img_pil = Image.open(claim.image.path)
                        exif = img_pil._getexif()
                        if exif:
                            # 36867 is DateTimeOriginal
                            date_str = exif.get(36867)
                            if date_str:
                                # Format: YYYY:MM:DD HH:MM:SS -> YYYY-MM-DD HH:MM
                                image_date = date_str.replace(':', '-', 2) 
                    except Exception as e:
                        print(f"Error reading EXIF date: {e}")

                    return render(request, 'result.html', {'claim': claim, 'image_date': image_date})
            
            except Exception as e:
                print(f"--- ERROR in processing: {e} ---")
                return render(request, 'result.html', {'claim': claim, 'image_date': 'Unknown', 'error_message': str(e)})
            
            except Exception as e:
                print(f"--- ERROR in processing: {e} ---")
                error_message = f"System Error: {e}"
        else:
            print(f"--- CHECKPOINT 2 FAILURE: Form Errors: {form.errors} ---")
    else:
        form = CropClaimForm(lang=current_lang)
    
    return render(request, 'upload.html', {'form': form, 'error_message': error_message})
@login_required
def history_list(request):
    # Fixed the typo from 'order_of' to 'order_by'
    claims = CropClaim.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'history.html', {'claims': claims})

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('upload')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def profile_view(request):
    user_claims = CropClaim.objects.filter(user=request.user)
    total_claims = user_claims.count()
    approved_claims = user_claims.filter(claim_status='Approved').count()
    pending_claims = user_claims.filter(claim_status='Submitted').count()
    rejected_claims = user_claims.filter(claim_status='Rejected').count()
    
    context = {
        'user': request.user,
        'total_claims': total_claims,
        'approved_claims': approved_claims,
        'pending_claims': pending_claims,
        'rejected_claims': rejected_claims,
    }
    return render(request, 'profile.html', context)

def set_language(request):
    if request.method == 'POST':
        lang = request.POST.get('language')
        next_url = request.POST.get('next', '/')
        if lang in ['en', 'hi', 'gu']:
            request.session['lang'] = lang
        return redirect(next_url)
    return redirect('/')


import random

def analyze_health_by_color(image_path):
    try:
        from PIL import Image
        img = Image.open(image_path).resize((100, 100))
        hsv_img = img.convert('HSV')
        
        green_pixel_count = 0
        brown_pixel_count = 0
        total_pixels = 100 * 100
        
        for pixel in hsv_img.getdata():
            h, s, v = pixel
            # Green: Hue roughly 25-100 (PIL 0-255 scale)
            if 25 < h < 100 and s > 20:
                green_pixel_count += 1
            # Brown/Yellow/Orange: Hue < 25 or > 230 (Reds/Oranges) or Yellows (approx 15-40 with low saturation/brightness checks)
            elif (h < 25 or h > 230) and s > 10:
                brown_pixel_count += 1
                
        green_ratio = green_pixel_count / total_pixels
        brown_ratio = brown_pixel_count / total_pixels
        
        return green_ratio, brown_ratio
    except Exception as e:
        print(f"Error analyzing color: {e}")
        return 0, 0

def run_ai_analysis(image_path):
    # Color-Based Analysis
    green_ratio, brown_ratio = analyze_health_by_color(image_path)
    
    print(f"Analysis Results - Green: {green_ratio:.2f}, Brown: {brown_ratio:.2f}")

    # Prioritize Damage Checks
    if brown_ratio > 0.6:
        # High Damage (Majority Brown)
        status = random.choice(['Drought Damage', 'Fungal Infection']) 
        damage = random.uniform(60, 95) 
        confidence = random.uniform(85, 99)
        damage_level = 'High'
        
    elif brown_ratio > 0.2 and green_ratio > 0.3:
        # Mixed / Partial Damage (Significant Green AND Brown)
        status = 'Nutrient Deficiency' if brown_ratio < 0.4 else 'Pest Attack'
        damage = random.uniform(20, 50) # Partial damage
        confidence = random.uniform(75, 90)
        damage_level = 'Medium'
        
    elif green_ratio > 0.4:
        # Mostly Green (Healthy)
        status = 'Healthy'
        damage = 0.0 # Strict 0 for healthy
        confidence = random.uniform(85, 99)
        damage_level = 'None'
    else:
        # Ambiguous / Unknown
        status = 'Unknown Analysis' 
        damage = random.uniform(5, 15)
        confidence = random.uniform(50, 70)
        damage_level = 'Low'
    
    # Calculate Payout
    if status == 'Healthy':
        payout = 0
    else:
        # ₹450 per 1% damage
        payout = damage * 450

    return status, round(damage, 2), round(payout, 2), damage_level, round(confidence, 2)

def calculate_image_hash(image_path):
    """
    Computes a dHash (difference hash) for the image to detect duplicates.
    """
    try:
        from PIL import Image
        img = Image.open(image_path).convert('L').resize((9, 8), Image.Resampling.LANCZOS)
        
        # Determine strict black/white based on difference between pixels
        pixels = list(img.getdata())
        difference = []
        for row in range(8):
            for col in range(8):
                pixel_left = pixels[row * 9 + col]
                pixel_right = pixels[row * 9 + col + 1]
                difference.append(pixel_left > pixel_right)
        
        # Convert binary difference to hex string
        decimal_value = 0
        for index, value in enumerate(difference):
            if value:
                decimal_value += 2**index
                
        return hex(decimal_value)[2:]
    except Exception as e:
        print(f"Error Hashing Image: {e}")
        return None

def is_blurry(image_path, threshold=100):
    """
    Checks if an image is blurry using the Variance of Laplacian method.
    Status: Basic Heuristic.
    """
    try:
        from PIL import Image, ImageFilter, ImageStat
        img = Image.open(image_path).convert('L') # Grayscale
        edges = img.filter(ImageFilter.FIND_EDGES)
        # Calculate variance of edges (Simple sharpness metric)
        stat = ImageStat.Stat(edges)
        variance = stat.var[0]
        # Lower variance = less edge detail = blurrier
        # Typical clear photos have variance > 100-300.
        # We use a conservative threshold to avoid false positives.
        return variance < threshold
    except Exception as e:
        print(f"Error checking blur: {e}")
        return False

def is_valid_crop(image_path):
    """
    Checks if image contains significant vegetation or soil colors.
    Status: Heuristic (Not AI Object Detection).
    """
    try:
        from PIL import Image
        img = Image.open(image_path).resize((100, 100)) # Resize for speed
        hsv_img = img.convert('HSV')
        
        green_pixel_count = 0
        brown_pixel_count = 0
        total_pixels = 100 * 100
        
        for pixel in hsv_img.getdata():
            h, s, v = pixel
            # HSV ranges (H is 0-255 in PIL)
            # Green: H approx 25-85 (PIL units: ~40-140 degrees mapped to 0-255? No, PIL H is 0-255)
            # Standard Green Hue is ~120deg. 120/360 * 255 = 85.
            # Range approx 20 - 100 seems safe for plants?
            
            # Simple Green Check:
            if 25 < h < 100 and s > 20:
                green_pixel_count += 1
            
            # Simple Brown/Soil Check (Orange/Red with lower brightness/saturation)
            elif (h < 25 or h > 230) and s > 10 and v < 200:
                brown_pixel_count += 1
                
        # If > 40% of image is "nature colors", accept it.
        # This rejects pure blue skies, gray roads, white walls, and distant/blurry landscapes.
        ratio = (green_pixel_count + brown_pixel_count) / total_pixels
        return ratio > 0.40 
    except Exception as e:
        print(f"Error checking crop content: {e}")
        return True # Fail open if error

def detect_crop_type(image_path):
    """
    Simulates AI Crop Classification with improved color-signature heuristics.
    Returns strings matching the keys in CropClaimForm.CROP_CHOICES.
    """
    try:
        from PIL import Image
        filename = image_path.lower()
        
        # Keyword check (Priority)
        if 'wheat' in filename: return 'wheat'
        if 'rice' in filename: return 'rice'
        if 'corn' in filename: return 'corn'
        if 'soy' in filename: return 'soybean'
        if 'cotton' in filename: return 'cotton'
        if 'cumin' in filename or 'jeera' in filename: return 'cumin'
        if 'bajra' in filename or 'millet' in filename: return 'bajra'
        if 'mustard' in filename: return 'mustard'

        # Color Heuristics (Secondary)
        img = Image.open(image_path).resize((50, 50))
        hsv_img = img.convert('HSV')
        pixels = list(hsv_img.getdata())
        total_pixels = len(pixels)
        
        yellow_count = 0
        white_count = 0
        green_count = 0
        
        for h, s, v in pixels:
            # Yellow (Mustard flowers): H ~ 30-50, S > 50, V > 150
            if 30 < h < 60 and s > 80 and v > 150:
                yellow_count += 1
            # White (Cotton bolls): S < 40, V > 200
            elif s < 40 and v > 200:
                white_count += 1
            # Green (General vegetation): H ~ 60-140, S > 40
            elif 60 < h < 150 and s > 40:
                green_count += 1
        
        yellow_ratio = yellow_count / total_pixels
        white_ratio = white_count / total_pixels
        
        if yellow_ratio > 0.1:
            print(f"Heuristic detect: Mustard (Yellow ratio: {yellow_ratio:.2f})")
            return 'mustard'
        if white_ratio > 0.15:
            print(f"Heuristic detect: Cotton (White ratio: {white_ratio:.2f})")
            return 'cotton'
        
        # Default/Random Assignment (Tertiary)
        choices = ['wheat', 'rice', 'corn', 'soybean', 'cotton', 'cumin', 'bajra', 'mustard']
        import zlib
        index = zlib.adler32(filename.encode()) % len(choices)
        return choices[index]
        
    except Exception as e:
        print(f"Error detecting crop: {e}")
        return 'wheat'

import random
def detect_crop_type(image_path):
    """
    Simulates AI Crop Classification.
    Since we don't have a trained model, we use filename heuristics for demo purposes.
    """
    try:
        filename = image_path.lower()
        
        if 'wheat' in filename:
            return 'wheat'
        elif 'rice' in filename:
            return 'rice'
        elif 'corn' in filename:
            return 'corn'
        elif 'soy' in filename:
            return 'soybean'
        elif 'cotton' in filename:
            return 'cotton'
        else:
            # Default or Random if no keyword found
            return random.choice(['wheat', 'rice', 'corn', 'soybean', 'cotton'])
    except Exception as e:
        print(f"Error detecting crop: {e}")
        return 'wheat'

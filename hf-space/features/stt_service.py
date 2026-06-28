"""
Speech-to-Text (STT) Service for Digit Recognition
"""

import json
import numpy as np
from pathlib import Path
from core.audio_utils import get_features, compare

# Configuration
DATA_DIR = Path("data")
DIGITS_FILE = DATA_DIR / "digits.json"
STATIC_DIGITS_FILE = Path("static/digits.json") # Keep as fallback if needed

# Global state for templates
digit_templates = {}

def load_templates():
    """Load digit templates from storage"""
    global digit_templates
    
    # Priority 1: Persistent storage
    if DIGITS_FILE.exists():
        try:
            with open(DIGITS_FILE, "r", encoding="utf-8") as f:
                digit_templates = json.load(f)
            print(f"✅ Loaded {len(digit_templates)} templates from persistent storage")
            return
        except Exception as e:
            print(f"⚠️ Failed to load from persistent storage: {e}")

    # Priority 2: Static file (read-only fallback)
    if STATIC_DIGITS_FILE.exists():
        try:
            with open(STATIC_DIGITS_FILE, "r", encoding="utf-8") as f:
                digit_templates = json.load(f)
            print(f"✅ Loaded {len(digit_templates)} templates from static file")
            return
        except Exception as e:
            print(f"⚠️ Failed to load from static file: {e}")

    # Fallback
    digit_templates = {str(i): [] for i in range(10)}
    print("⚠️ No templates found, using empty set")

def save_templates():
    """Save templates to persistent storage"""
    try:
        DATA_DIR.mkdir(exist_ok=True)
        with open(DIGITS_FILE, "w", encoding="utf-8") as f:
            json.dump(digit_templates, f, indent=2)
        print("💾 Saved templates to persistent storage")
    except Exception as e:
        print(f"❌ Failed to save templates: {e}")

def get_all_templates() -> dict:
    return digit_templates

def recognize(audio_data: np.ndarray, threshold: float = 0.8) -> dict:
    """Recognize a digit from audio data"""
    input_vec = get_features(audio_data)
    best_digit = None
    max_similarity = 0
    all_scores = {}

    for digit, template in digit_templates.items():
        if not template or len(template) == 0:
            continue
        
        similarity = compare(template, input_vec)
        all_scores[digit] = similarity
        
        if similarity > max_similarity:
            max_similarity = similarity
            best_digit = digit
    
    if max_similarity < threshold:
        return {"digit": None, "confidence": max_similarity, "allScores": all_scores}
    
    return {"digit": best_digit, "confidence": max_similarity, "allScores": all_scores}

def register_average(digit: str, audio_files: list) -> list:
    """Create an averaged template from multiple audio files"""
    feature_vectors = []
    for file in audio_files:
        audio_data = np.frombuffer(file.read(), dtype=np.float32)
        feature_vec = get_features(audio_data)
        feature_vectors.append(feature_vec)
    
    avg_vec = np.mean(feature_vectors, axis=0).tolist()
    digit_templates[digit] = avg_vec
    save_templates()
    return avg_vec

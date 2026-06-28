"""
Speaker Identification Service
Extracts and manages voiceprints to identify who is speaking.
"""

import json
import numpy as np
from pathlib import Path
from core.audio_utils import get_features, compare

# Configuration
DATA_DIR = Path("data")
VOICEPRINTS_FILE = DATA_DIR / "voiceprints.json"

# Global state for voiceprints
# { "User Name": [feature_vector], ... }
voiceprints = {}

def load_voiceprints():
    """Load registered voiceprints from storage"""
    global voiceprints
    if VOICEPRINTS_FILE.exists():
        try:
            with open(VOICEPRINTS_FILE, "r", encoding="utf-8") as f:
                voiceprints = json.load(f)
            print(f"✅ Loaded {len(voiceprints)} voiceprints")
        except Exception as e:
            print(f"⚠️ Failed to load voiceprints: {e}")
            voiceprints = {}
    else:
        voiceprints = {}
        save_voiceprints()

def save_voiceprints():
    """Save voiceprints to persistent storage"""
    try:
        DATA_DIR.mkdir(exist_ok=True)
        with open(VOICEPRINTS_FILE, "w", encoding="utf-8") as f:
            json.dump(voiceprints, f, indent=2)
        print("💾 Saved voiceprints to persistent storage")
    except Exception as e:
        print(f"❌ Failed to save voiceprints: {e}")

def get_all_speakers() -> list:
    """Return list of registered speaker names"""
    return list(voiceprints.keys())

def identify(audio_data: np.ndarray, threshold: float = 0.7) -> dict:
    """Identify the speaker from audio data"""
    input_vec = get_features(audio_data)
    best_speaker = None
    max_similarity = 0
    all_scores = {}

    for speaker, print_vec in voiceprints.items():
        if not print_vec:
            continue
        
        similarity = compare(print_vec, input_vec)
        all_scores[speaker] = similarity
        
        if similarity > max_similarity:
            max_similarity = similarity
            best_speaker = speaker
    
    if max_similarity < threshold:
        return {"speaker": "Unknown", "confidence": max_similarity, "allScores": all_scores}
    
    return {"speaker": best_speaker, "confidence": max_similarity, "allScores": all_scores}

def register_speaker(name: str, audio_files: list) -> list:
    """Register or update a speaker's voiceprint using multiple samples"""
    feature_vectors = []
    for file in audio_files:
        # Read file content and convert to numpy
        audio_bytes = file.file.read()
        audio_np = np.frombuffer(audio_bytes, dtype=np.float32)
        feature_vec = get_features(audio_np)
        feature_vectors.append(feature_vec)
    
    # Average the feature vectors to create a stable voiceprint
    avg_vec = np.mean(feature_vectors, axis=0).tolist()
    voiceprints[name] = avg_vec
    save_voiceprints()
    return avg_vec

def delete_speaker(name: str):
    """Remove a speaker from registration"""
    if name in voiceprints:
        del voiceprints[name]
        save_voiceprints()
        return True
    return False

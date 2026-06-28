"""
Voice Digit STT Server v2
FastAPI backend for voice digit recognition
"""

import json
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import uvicorn

app = FastAPI(title="Voice Digit STT API")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
digit_templates = {}
DIGITS_FILE = Path(__file__).parent / "digits.json"


def load_digit_templates():
    """Load digit templates from JSON file"""
    global digit_templates
    if DIGITS_FILE.exists():
        with open(DIGITS_FILE, "r", encoding="utf-8") as f:
            digit_templates = json.load(f)
        print(f"✅ Loaded {len(digit_templates)} digit templates")
    else:
        digit_templates = {str(i): [] for i in range(10)}
        save_digit_templates()


def save_digit_templates():
    """Save digit templates to JSON file"""
    with open(DIGITS_FILE, "w", encoding="utf-8") as f:
        json.dump(digit_templates, f, indent=2)


def get_features(audio_data: np.ndarray) -> list:
    """
    Extract 16-dimensional feature vector from audio using FFT
    """
    # Normalize amplitude
    if np.max(np.abs(audio_data)) > 0:
        audio_data = audio_data / np.max(np.abs(audio_data))
    
    # FFT and split into 16 bands
    fft = np.abs(np.fft.rfft(audio_data))
    features = np.mean(np.array_split(fft, 16), axis=1)
    return features.tolist()


def get_features_temporal(audio_data: np.ndarray) -> list:
    """
    Extract features with temporal segmentation (3 segments)
    Returns 24-dimensional vector (8 bands × 3 segments)
    """
    # Normalize amplitude
    if np.max(np.abs(audio_data)) > 0:
        audio_data = audio_data / np.max(np.abs(audio_data))
    
    # Split audio into 3 temporal segments
    segment_size = len(audio_data) // 3
    segments = [
        audio_data[:segment_size],
        audio_data[segment_size:segment_size*2],
        audio_data[segment_size*2:]
    ]
    
    # Extract FFT features from each segment
    all_features = []
    for seg in segments:
        if len(seg) > 0:
            fft = np.abs(np.fft.rfft(seg))
            seg_features = np.mean(np.array_split(fft, 8), axis=1)
            all_features.extend(seg_features.tolist())
    
    return all_features


def compare(vec_a: list, vec_b: list) -> float:
    """Calculate cosine similarity between two vectors"""
    a, b = np.array(vec_a), np.array(vec_b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def update_profile(current_vec: list, new_vec: list, learning_rate: float = 0.1) -> list:
    """Blend new data into existing profile"""
    c = np.array(current_vec)
    n = np.array(new_vec)
    updated = (c * (1.0 - learning_rate)) + (n * learning_rate)
    return updated.tolist()


@app.on_event("startup")
async def startup_event():
    """Load digit templates on startup"""
    load_digit_templates()


@app.get("/")
async def root():
    """Serve the main HTML page"""
    return FileResponse(Path(__file__).parent / "index.html")


@app.get("/admin")
async def admin_page():
    """Serve the admin HTML page"""
    return FileResponse(Path(__file__).parent / "admin.html")


@app.get("/api/templates")
async def get_templates():
    """Get current digit templates"""
    return digit_templates


@app.post("/api/templates")
async def save_templates(templates: dict):
    """Save digit templates"""
    global digit_templates
    digit_templates = templates
    save_digit_templates()
    return {"status": "ok", "count": len(templates)}


@app.post("/api/recognize")
async def recognize_digit(file: UploadFile = File(...), threshold: float = 0.8):
    """
    Recognize spoken digit from uploaded audio
    """
    try:
        # Read audio data
        audio_bytes = await file.read()
        audio_data = np.frombuffer(audio_bytes, dtype=np.float32)
        
        # Extract features
        input_vec = get_features(audio_data)
        
        # Compare with all digit templates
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
        
        # Return result
        if max_similarity < threshold:
            return {
                "digit": None,
                "confidence": max_similarity,
                "allScores": all_scores,
                "message": "信頼度が閾値未満です"
            }
        
        return {
            "digit": best_digit,
            "confidence": max_similarity,
            "allScores": all_scores,
            "message": f"認識結果：{best_digit}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/register/{digit}")
async def register_digit(digit: str, file: UploadFile = File(...)):
    """
    Register a digit template from uploaded audio
    """
    try:
        # Read audio data
        audio_bytes = await file.read()
        audio_data = np.frombuffer(audio_bytes, dtype=np.float32)
        
        # Extract features
        feature_vec = get_features(audio_data)
        
        # Store template
        digit_templates[digit] = feature_vec
        save_digit_templates()
        
        return {
            "status": "ok",
            "digit": digit,
            "featureVector": feature_vec
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/register/{digit}/average")
async def register_digit_average(digit: str, files: list[UploadFile] = File(...)):
    """
    Register digit with multiple samples (averaged for better accuracy)
    """
    try:
        if len(files) != 3:
            raise HTTPException(status_code=400, detail="Exactly 3 audio files required")
        
        feature_vectors = []
        for file in files:
            audio_bytes = await file.read()
            audio_data = np.frombuffer(audio_bytes, dtype=np.float32)
            feature_vec = get_features(audio_data)
            feature_vectors.append(feature_vec)
        
        # Calculate average vector
        avg_vec = np.mean(feature_vectors, axis=0).tolist()
        
        # Store template
        digit_templates[digit] = avg_vec
        save_digit_templates()
        
        return {
            "status": "ok",
            "digit": digit,
            "featureVector": avg_vec
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "templates_loaded": len(digit_templates)}


if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)

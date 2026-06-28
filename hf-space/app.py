"""
Main FastAPI Application - API Router
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uvicorn
import os

# Import feature services
from features import stt_service, speaker_id_service, ja_stt_service

# Configuration
STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Voice App API")

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.on_event("startup")
async def startup_event():
    stt_service.load_templates()
    speaker_id_service.load_voiceprints()

# --- HTML Pages ---

@app.get("/")
async def serve_index_page():
    return FileResponse(STATIC_DIR / "index.html")

@app.get("/num-stt")
async def serve_num_stt_page():
    return FileResponse(STATIC_DIR / "num_stt.html")

@app.get("/admin")
async def serve_admin_page():
    return FileResponse(STATIC_DIR / "admin.html")

@app.get("/speaker")
async def serve_speaker_page():
    return FileResponse(STATIC_DIR / "speaker_id.html")

@app.get("/ja-stt")
async def serve_ja_stt_page():
    return FileResponse(STATIC_DIR / "ja_stt.html")

# --- STT API Endpoints ---

@app.get("/api/stt/templates")
async def get_stt_templates():
    return stt_service.get_all_templates()

@app.post("/api/stt/recognize")
async def recognize_digit_endpoint(file: UploadFile = File(...)):
    try:
        audio_data = file.file.read()
        import numpy as np
        audio_np = np.frombuffer(audio_data, dtype=np.float32)
        result = stt_service.recognize(audio_np)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/stt/register/{digit}/average")
async def register_digit_average_endpoint(digit: str, files: list[UploadFile] = File(...)):
    try:
        result_vec = stt_service.register_average(digit, files)
        return {"status": "ok", "digit": digit, "featureVector": result_vec}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- Speaker ID API Endpoints ---

@app.get("/api/speaker/list")
async def get_speakers():
    return speaker_id_service.get_all_speakers()

@app.post("/api/speaker/identify")
async def identify_speaker_endpoint(file: UploadFile = File(...)):
    try:
        audio_data = file.file.read()
        import numpy as np
        audio_np = np.frombuffer(audio_data, dtype=np.float32)
        result = speaker_id_service.identify(audio_np)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/speaker/register/{name}")
async def register_speaker_endpoint(name: str, files: list[UploadFile] = File(...)):
    try:
        result_vec = speaker_id_service.register_speaker(name, files)
        return {"status": "ok", "name": name, "voiceprint": result_vec}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/speaker/{name}")
async def delete_speaker_endpoint(name: str):
    if speaker_id_service.delete_speaker(name):
        return {"status": "ok", "message": f"Speaker {name} deleted"}
    raise HTTPException(status_code=404, detail="Speaker not found")

# --- Japanese STT API Endpoints ---

@app.post("/api/ja-stt/recognize")
async def recognize_ja_endpoint(file: UploadFile = File(...)):
    try:
        audio_bytes = await file.read()
        result = ja_stt_service.recognize_japanese(audio_bytes)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- Health Check ---

@app.get("/api/health")
async def health_check():
    templates = stt_service.get_all_templates()
    return {
        "status": "healthy",
        "stt_templates_loaded": len(templates),
        "stt_templates_registered": sum(1 for t in templates.values() if t and len(t) > 0)
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=True)

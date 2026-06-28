"""
Japanese Speech-to-Text (ja-STT) Service
Uses Google Speech Recognition via SpeechRecognition library.
"""

import speech_recognition as sr
import io
from pydub import AudioSegment

def recognize_japanese(audio_bytes: bytes) -> dict:
    """
    Recognize Japanese speech from raw float32 audio bytes.
    """
    try:
        # Convert raw float32 samples to WAV for SpeechRecognition
        # Assuming 44100Hz mono from recorder.js
        audio = AudioSegment(
            data=audio_bytes,
            sample_width=4, # float32 is 4 bytes
            frame_rate=44100,
            channels=1
        )
        
        # SpeechRecognition works better with standard PCM WAV
        wav_io = io.BytesIO()
        audio.export(wav_io, format="wav")
        wav_io.seek(0)
        
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_io) as source:
            audio_data = recognizer.record(source)
            
        # Perform recognition using Google (free tier, no API key required for light use)
        text = recognizer.recognize_google(audio_data, language="ja-JP")
        
        return {
            "status": "ok",
            "text": text,
            "method": "google-free"
        }
    except sr.UnknownValueError:
        return {"status": "error", "message": "音声が聞き取れませんでした"}
    except sr.RequestError as e:
        return {"status": "error", "message": f"認識サービスに接続できません: {e}"}
    except Exception as e:
        return {"status": "error", "message": f"予期せぬエラー: {str(e)}"}

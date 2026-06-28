"""
Core Audio Processing Utilities
"""

import numpy as np

def get_features(audio_data: np.ndarray) -> list:
    """
    Extract 16-dimensional feature vector from audio using FFT with resampling.
    """
    if np.max(np.abs(audio_data)) > 0:
        audio_data = audio_data / np.max(np.abs(audio_data))
    
    fft = np.abs(np.fft.rfft(audio_data))
    
    fixed_size = 256
    x_old = np.linspace(0, 1, len(fft))
    x_new = np.linspace(0, 1, fixed_size)
    fft_resampled = np.interp(x_new, x_old, fft)
    
    features = np.mean(np.array_split(fft_resampled, 16), axis=1)
    return features.tolist()

def compare(vec_a: list, vec_b: list) -> float:
    """Calculate cosine similarity between two vectors"""
    a, b = np.array(vec_a), np.array(vec_b)
    if len(a) != len(b):
        return 0.0
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))

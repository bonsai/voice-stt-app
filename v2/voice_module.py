"""
Voice Recognition Module v2
Core voice feature extraction and matching logic
"""

import numpy as np
import json
from pathlib import Path
from typing import Optional


class VoiceDigitRecognizer:
    """Voice digit recognition using FFT-based feature matching"""
    
    def __init__(self, digits_file: str = "digits.json", threshold: float = 0.8):
        self.digits_file = Path(digits_file)
        self.threshold = threshold
        self.digit_templates = {}
        self.load_templates()
    
    def load_templates(self):
        """Load digit templates from JSON file"""
        if self.digits_file.exists():
            with open(self.digits_file, "r", encoding="utf-8") as f:
                self.digit_templates = json.load(f)
            print(f"✅ Loaded {len(self.digit_templates)} digit templates")
        else:
            self.digit_templates = {str(i): [] for i in range(10)}
            self.save_templates()
    
    def save_templates(self):
        """Save digit templates to JSON file"""
        with open(self.digits_file, "w", encoding="utf-8") as f:
            json.dump(self.digit_templates, f, indent=2)
    
    def get_features(self, audio_data: np.ndarray) -> list:
        """
        Extract 16-dimensional feature vector from audio using FFT
        
        Args:
            audio_data: Audio samples as numpy array
            
        Returns:
            16-dimensional feature vector
        """
        # Normalize amplitude
        if np.max(np.abs(audio_data)) > 0:
            audio_data = audio_data / np.max(np.abs(audio_data))
        
        # FFT and split into 16 bands
        fft = np.abs(np.fft.rfft(audio_data))
        features = np.mean(np.array_split(fft, 16), axis=1)
        return features.tolist()
    
    def get_features_temporal(self, audio_data: np.ndarray) -> list:
        """
        Extract features with temporal segmentation (3 segments)
        Returns 24-dimensional vector (8 bands × 3 segments)
        
        Args:
            audio_data: Audio samples as numpy array
            
        Returns:
            24-dimensional feature vector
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
    
    def compare(self, vec_a: list, vec_b: list) -> float:
        """
        Calculate cosine similarity between two vectors
        
        Args:
            vec_a: First feature vector
            vec_b: Second feature vector
            
        Returns:
            Cosine similarity (0.0 to 1.0)
        """
        a, b = np.array(vec_a), np.array(vec_b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))
    
    def update_profile(self, current_vec: list, new_vec: list, 
                       learning_rate: float = 0.1) -> list:
        """
        Blend new data into existing profile (for continuous learning)
        
        Args:
            current_vec: Current template vector
            new_vec: New feature vector
            learning_rate: How much to weight the new data (0.0 to 1.0)
            
        Returns:
            Updated template vector
        """
        c = np.array(current_vec)
        n = np.array(new_vec)
        updated = (c * (1.0 - learning_rate)) + (n * learning_rate)
        return updated.tolist()
    
    def recognize(self, audio_data: np.ndarray) -> dict:
        """
        Recognize spoken digit from audio
        
        Args:
            audio_data: Audio samples as numpy array
            
        Returns:
            Recognition result dict with digit, confidence, and all scores
        """
        # Extract features
        input_vec = self.get_features(audio_data)
        
        # Compare with all digit templates
        best_digit = None
        max_similarity = 0
        all_scores = {}
        
        for digit, template in self.digit_templates.items():
            if not template or len(template) == 0:
                continue
            
            similarity = self.compare(template, input_vec)
            all_scores[digit] = similarity
            
            if similarity > max_similarity:
                max_similarity = similarity
                best_digit = digit
        
        # Return result
        if max_similarity < self.threshold:
            return {
                "digit": None,
                "confidence": max_similarity,
                "allScores": all_scores,
                "recognized": False
            }
        
        return {
            "digit": best_digit,
            "confidence": max_similarity,
            "allScores": all_scores,
            "recognized": True
        }
    
    def register(self, digit: str, audio_data: np.ndarray) -> list:
        """
        Register a digit template
        
        Args:
            digit: Digit character ("0"-"9")
            audio_data: Audio samples as numpy array
            
        Returns:
            Feature vector for the registered digit
        """
        feature_vec = self.get_features(audio_data)
        self.digit_templates[digit] = feature_vec
        self.save_templates()
        return feature_vec
    
    def register_average(self, digit: str, audio_samples: list[np.ndarray]) -> list:
        """
        Register digit with multiple samples (averaged for better accuracy)
        
        Args:
            digit: Digit character ("0"-"9")
            audio_samples: List of audio sample arrays
            
        Returns:
            Averaged feature vector
        """
        if len(audio_samples) < 1:
            raise ValueError("At least one audio sample required")
        
        feature_vectors = [self.get_features(sample) for sample in audio_samples]
        
        # Calculate average vector
        avg_vec = np.mean(feature_vectors, axis=0).tolist()
        
        self.digit_templates[digit] = avg_vec
        self.save_templates()
        return avg_vec
    
    def has_templates(self) -> bool:
        """Check if any digit templates are registered"""
        return any(
            template and len(template) > 0 
            for template in self.digit_templates.values()
        )
    
    def get_template_status(self) -> dict:
        """Get registration status for all digits"""
        return {
            digit: len(template) > 0 if template else False
            for digit, template in self.digit_templates.items()
        }


# CLI for testing
if __name__ == "__main__":
    import sys
    
    recognizer = VoiceDigitRecognizer()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "status":
            print("Digit template status:")
            for digit, registered in recognizer.get_template_status().items():
                status = "✅" if registered else "⚪"
                print(f"  {digit}: {status}")
        elif sys.argv[1] == "reset":
            recognizer.digit_templates = {str(i): [] for i in range(10)}
            recognizer.save_templates()
            print("✅ Reset all digit templates")
        else:
            print("Usage: python voice_module.py [status|reset]")
    else:
        print("Voice Digit Recognizer v2")
        print("Usage: python voice_module.py [status|reset]")
        print(f"Templates loaded: {recognizer.has_templates()}")

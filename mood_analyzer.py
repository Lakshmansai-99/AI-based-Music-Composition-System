from transformers import pipeline
import librosa
import numpy as np

class MoodAnalyzer:
    def __init__(self):
        # Sentiment analysis pipeline
        self.sentiment_model = pipeline("sentiment-analysis")

    def analyze_mood(self, text: str) -> str:
        """Analyze mood from text input"""
        result = self.sentiment_model(text)[0]
        label = result["label"]

        if label == "POSITIVE":
            return "happy"
        elif label == "NEGATIVE":
            return "sad"
        else:
            return "calm"

    def analyze_audio(self, audio_file) -> str:
        """Analyze mood from audio input (energy-based example)"""
        y, sr = librosa.load(audio_file, sr=None)
        rms = np.mean(librosa.feature.rms(y=y))

        if rms > 0.05:
            return "energetic"
        elif rms > 0.02:
            return "calm"
        else:
            return "sad"

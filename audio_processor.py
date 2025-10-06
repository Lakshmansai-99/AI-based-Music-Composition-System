import numpy as np
import torch
from scipy.io.wavfile import write
from pydub import AudioSegment
import os
import tempfile

# --- Configure pydub to use local FFmpeg executables ---
AudioSegment.converter = r"C:\AI_music_composition\ffmpeg\bin\ffmpeg.exe"
AudioSegment.ffprobe = r"C:\AI_music_composition\ffmpeg\bin\ffprobe.exe"


class AudioProcessor:
    def __init__(self, sample_rate=32000):
        self.sample_rate = sample_rate
        self.temp_dir = tempfile.gettempdir()

    def tensor_to_wav(self, audio_tensor, filename="generated.wav"):
        """Convert raw tensor to wav file"""
        if isinstance(audio_tensor, torch.Tensor):
            audio_array = audio_tensor.squeeze().cpu().numpy()
        else:
            audio_array = np.array(audio_tensor)

        # Normalize between -1 and 1
        audio_array = audio_array / np.max(np.abs(audio_array))

        path = os.path.join(self.temp_dir, filename)
        write(path, self.sample_rate, audio_array.astype(np.float32))
        return path

    def wav_to_mp3(self, wav_path, filename="generated.mp3"):
        """Convert wav → mp3 using pydub"""
        sound = AudioSegment.from_wav(wav_path)
        mp3_path = os.path.join(self.temp_dir, filename)
        sound.export(mp3_path, format="mp3", bitrate="192k")
        return mp3_path

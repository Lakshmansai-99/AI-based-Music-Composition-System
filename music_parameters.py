import random

class MusicParameterProcessor:
    def __init__(self):
        # Mood → key mapping
        self.mood_to_key = {
            "happy": "C Major",
            "sad": "A Minor",
            "calm": "D Major",
            "energetic": "G Major",
            "mysterious": "E Minor",
            "romantic": "F Major",
        }

        # Mood → instruments mapping
        self.mood_to_instruments = {
            "happy": ["acoustic guitar", "drums", "piano"],
            "sad": ["piano", "violin", "cello"],
            "calm": ["flute", "harp", "soft strings"],
            "energetic": ["electric guitar", "drums", "bass"],
            "mysterious": ["synth pads", "bells", "strings"],
            "romantic": ["piano", "violin", "acoustic guitar"],
        }

        # Chord progressions and dynamics options
        self.chords = ["I–V–vi–IV", "ii–V–I", "i–VI–III–VII", "iv–V–i"]
        self.dynamics = ["Soft", "Moderate", "Loud"]
        self.rhythms = ["Swing", "Straight", "Polyrhythmic"]
        self.complexity = ["Simple", "Moderate", "Complex"]
        self.harmony = ["Minimal", "Layered", "Rich"]
        self.effects = ["Reverb", "Delay", "Chorus", "Distortion"]
        self.structure = ["Intro–Verse–Chorus", "Verse–Chorus–Bridge", "Theme–Variation"]

    def generate_parameters(self, mood, tempo=100, genre="Electronic"):
        """Generate extended music parameters based on mood, tempo, and genre"""
        key = self.mood_to_key.get(mood, "C Major")
        instruments = self.mood_to_instruments.get(mood, ["Piano"])

        parameters = {
            "Mood": mood,
            "Genre": genre,
            "Tempo (BPM)": tempo,
            "Key/Scale": key,
            "Chord Progression": random.choice(self.chords),
            "Instrumentation": random.sample(instruments, k=min(3, len(instruments))),
            "Dynamics": random.choice(self.dynamics),
            "Rhythm Style": random.choice(self.rhythms),
            "Energy Level": random.choice(["Low", "Medium", "High"]),
            "Melody Complexity": random.choice(self.complexity),
            "Harmony Depth": random.choice(self.harmony),
            "Effects": random.choice(self.effects),
            "Structure": random.choice(self.structure),
        }
        return parameters

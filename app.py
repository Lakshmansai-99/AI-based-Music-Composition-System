import streamlit as st
from mood_analyzer import MoodAnalyzer
from music_parameters import MusicParameterProcessor
from audio_processor import AudioProcessor
from transformers import pipeline
from pathlib import Path
from auth_utils import signup, login, add_history

# --- Page Setup ---
st.set_page_config(page_title="Whispers of the Wires", page_icon="🎵", layout="wide")

# --- Initialize session_state variables ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "page_ready" not in st.session_state:
    st.session_state.page_ready = False

# --- If user just logged in, mark page_ready ---
if st.session_state.get("page_ready"):
    st.session_state.page_ready = False  # reset flag, continue to main app

# --- Login / Signup Page ---
if not st.session_state.logged_in:
    st.title("🔐 Login / Sign Up")
    auth_mode = st.radio("Select Mode", ["Login", "Sign Up"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Submit"):
        if auth_mode == "Sign Up":
            success, msg = signup(username, password)
            if success:
                st.success(msg)
            else:
                st.error(msg)
        else:
            success, user = login(username, password)
            if success:
                st.session_state.logged_in = True
                st.session_state.current_user = user
                st.success(f"Welcome, {username}!")
                st.session_state.page_ready = True  # mark ready to load main app
            else:
                st.error(user)
    st.stop()  # Stop the rest of the app until login

# --- CSS Styling ---
st.markdown("""
<style>
.main-header { background-color: #1E3A8A; color: white; padding: 15px; border-radius: 10px; text-align: center; font-size: 28px; font-weight: bold; }
.sub-header { text-align: center; font-size: 18px; color: #e0e7ff; margin-bottom: 25px; }
.section-box { border: 1px solid #ddd; border-radius: 10px; padding: 15px; margin-top: 20px; background-color: #f9f9f9; }
</style>
<div class="main-header">🎵 Whispers of the Wires</div>
<div class="sub-header">AI-Powered Music Composition</div>
""", unsafe_allow_html=True)

# --- Load Models (Cached) ---
@st.cache_resource
def load_models():
    analyzer = MoodAnalyzer()
    processor = MusicParameterProcessor()
    try:
        musicgen = pipeline("text-to-audio", model="facebook/musicgen-small")
    except Exception:
        musicgen = None
    return analyzer, processor, musicgen

analyzer, processor, musicgen = load_models()
audio_processor = AudioProcessor()

# --- Sidebar Navigation ---
st.sidebar.header("📌 Navigation")
page = st.sidebar.radio("Go to:", ["Music Composer", "History", "About Us", "How to Use"])

# --- Music Composer Page ---
if page == "Music Composer":
    st.sidebar.header("🎛️ Music Controls")
    input_mode = st.sidebar.radio("Select Input Mode:", ["Text Prompt", "Upload Audio"])
    tempo = st.sidebar.slider("Tempo (BPM)", 60, 180, 100)
    genre = st.sidebar.selectbox("Genre", ["Classical", "Lo-fi", "Jazz", "Electronic", "Rock"])

    if "mood" not in st.session_state: st.session_state.mood = None
    if "music_params" not in st.session_state: st.session_state.music_params = None
    if "audio_path" not in st.session_state: st.session_state.audio_path = None

    # 1️⃣ Mood Analysis
    st.markdown("## 1️⃣ Analyze Mood")
    if input_mode == "Text Prompt":
        user_text = st.text_area("Enter how you feel or describe the vibe you want:")
        if st.button("🔍 Analyze Mood"):
            if user_text.strip():
                st.session_state.mood = analyzer.analyze_mood(user_text)
                st.success(f"✅ Detected Mood: **{st.session_state.mood}**")
            else:
                st.warning("⚠️ Please enter some text for mood analysis.")
    else:
        audio_file = st.file_uploader("Upload a voice note / audio file", type=["wav", "mp3"])
        if audio_file is not None:
            st.audio(audio_file)
            if st.button("🔍 Analyze Audio Mood"):
                st.session_state.mood = analyzer.analyze_audio(audio_file)
                st.success(f"✅ Detected Mood: **{st.session_state.mood}**")

    # 2️⃣ Generate Music Parameters
    st.markdown("## 2️⃣ Generate Music Parameters")
    if st.button("🎶 Generate Parameters"):
        if st.session_state.mood:
            try:
                st.session_state.music_params = processor.generate_parameters(
                    st.session_state.mood, tempo=tempo, genre=genre
                )
                st.json(st.session_state.music_params)
            except Exception as e:
                st.error(f"⚠️ Error generating music parameters: {e}")
        else:
            st.warning("⚠️ Please analyze mood first.")

    # 3️⃣ Compose Music
    st.markdown("## 3️⃣ Compose Music")
    if st.button("🎵 Compose Music"):
        if st.session_state.mood and st.session_state.music_params:
            if not musicgen:
                st.error("❌ MusicGen model failed to load.")
            else:
                prompt = f"{st.session_state.mood} music with {', '.join(st.session_state.music_params['Instrumentation'])}, tempo around {st.session_state.music_params['Tempo (BPM)']} BPM, in {st.session_state.music_params['Key/Scale']} key"
                st.info(f"🎶 Prompt for AI Composition:\n{prompt}")

                with st.spinner("Generating audio with AI..."):
                    try:
                        output = musicgen(prompt, forward_params={"do_sample": True, "max_new_tokens": 512})
                        audio_tensor = output["audio"]

                        wav_path = audio_processor.tensor_to_wav(audio_tensor, "generated.wav")
                        mp3_path = audio_processor.wav_to_mp3(wav_path, "generated.mp3")
                        st.session_state.audio_path = mp3_path

                        with open(mp3_path, "rb") as f:
                            st.audio(f.read(), format="audio/mp3")
                            f.seek(0)
                            st.download_button("📥 Download MP3", data=f.read(), file_name="composition.mp3", mime="audio/mp3")

                        # Save to history
                        add_history(st.session_state.current_user['username'], prompt, mp3_path)
                        st.success("🎉 Music generated and saved to your history!")
                    except Exception as e:
                        st.error(f"❌ Error generating music: {e}")
        else:
            st.warning("⚠️ Analyze mood and generate parameters first.")

# --- Music History Page ---
elif page == "History":
    st.markdown("## 📜 Music History")
    history = st.session_state.current_user.get("history", [])
    if not history:
        st.info("No music history yet!")
    else:
        for i, entry in enumerate(history[::-1], 1):
            st.markdown(f"**{i}. {entry['date']}**")
            st.markdown(f"Prompt: {entry['prompt']}")
            if Path(entry['file_path']).exists():
                with open(entry['file_path'], "rb") as f:
                    st.audio(f.read(), format="audio/mp3")

# --- About Us Page ---
elif page == "About Us":
    st.markdown("""
    <div class="section-box">
    <h3>ℹ️ About Us</h3>
    <p>This project is an <b>AI Music Composer</b>. Generates music from mood, lyrics, or style prompts.</p>
    <h4>✨ Features</h4>
    <ul>
        <li>📝 Enter your own prompt</li>
        <li>🎤 Choose lyrics, mood, and style</li>
        <li>🎼 Generate customized music</li>
        <li>📥 Download your creation</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)

# --- How to Use Page ---
elif page == "How to Use":
    st.markdown("""
    <div class="section-box">
    <h3>🛠️ How to Use This App</h3>
    <ol>
        <li>Choose a <b>text prompt</b> or upload an <b>audio file</b>.</li>
        <li>Click <b>Analyze Mood</b>.</li>
        <li>Generate music parameters (scale, tempo, instruments).</li>
        <li>Click <b>Compose Music</b> to create your AI track.</li>
        <li>🎧 Listen, visualize, and download your music!</li>
    </ol>
    </div>
    """, unsafe_allow_html=True)

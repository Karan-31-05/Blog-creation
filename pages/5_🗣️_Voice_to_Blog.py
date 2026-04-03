"""
🗣️ Voice to Blog — Record audio from microphone and convert to blog post.
"""

import streamlit as st
import os
import sys
import time
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Heavy ML imports are lazy-loaded when processing starts
from src.tone_engine import get_tone_profiles, get_content_formats
from src.translator import get_supported_languages
from src.storage import save_to_history

st.set_page_config(page_title="Voice to Blog — BlogForge AI", page_icon="🗣️", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', sans-serif !important; }
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important; border: none !important;
        border-radius: 12px !important; font-weight: 600 !important;
    }
    .voice-hero {
        background: linear-gradient(145deg, rgba(99, 102, 241, 0.1), rgba(6, 182, 212, 0.05));
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 16px;
        padding: 40px;
        text-align: center;
        margin-bottom: 24px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style="background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
   background-clip: text; font-size: 36px; text-align: center;">
    🗣️ Voice to Blog
</h1>
<p style="color: #94a3b8; text-align: center;">Speak your ideas and let AI transform them into structured blog posts</p>
""", unsafe_allow_html=True)

st.markdown("""
<div class="voice-hero">
    <div style="font-size: 64px; margin-bottom: 16px;">🎙️</div>
    <div style="font-size: 20px; font-weight: 600; margin-bottom: 8px;">Record or Upload Audio</div>
    <div style="color: #94a3b8; font-size: 14px;">
        Upload an audio recording of your voice, and we'll transcribe it into a blog post
    </div>
</div>
""", unsafe_allow_html=True)

# ── Settings ─────────────────────────────────────────────
with st.expander("⚙️ Blog Settings", expanded=True):
    vc1, vc2, vc3 = st.columns(3)
    with vc1:
        languages = get_supported_languages()
        v_language = st.selectbox("🌍 Output Language", list(languages.keys()),
                                  format_func=lambda x: languages[x], key="voice_lang")
    with vc2:
        tones = get_tone_profiles()
        v_tone = st.selectbox("🎭 Tone", list(tones.keys()),
                              format_func=lambda x: f"{tones[x]['icon']} {tones[x]['name']}",
                              index=1, key="voice_tone")
    with vc3:
        formats = get_content_formats()
        v_format = st.selectbox("📄 Format", list(formats.keys()),
                                format_func=lambda x: f"{formats[x]['icon']} {formats[x]['name']}",
                                key="voice_format")

# ── Audio Input ──────────────────────────────────────────
st.markdown("### 🎤 Audio Input")

input_method = st.radio(
    "Choose input method:",
    ["📁 Upload Audio File", "🎙️ Record with Microphone"],
    horizontal=True,
    key="voice_input_method"
)

audio_path = None

if input_method == "📁 Upload Audio File":
    audio_file = st.file_uploader(
        "Upload your voice recording",
        type=["mp3", "wav", "m4a", "ogg", "webm"],
        key="voice_upload"
    )
    if audio_file:
        st.audio(audio_file)
        if st.button("🚀 Convert to Blog", type="primary", key="voice_process_upload"):
            with st.spinner("Saving audio..."):
                fd, temp_path = tempfile.mkstemp(suffix="." + audio_file.name.split('.')[-1])
                with os.fdopen(fd, 'wb') as f:
                    f.write(audio_file.getvalue())
                audio_path = temp_path

else:
    # Microphone recording using streamlit's built-in audio input
    st.info("🎙️ Use the audio recorder below to record your voice. Click to start/stop recording.")
    
    try:
        audio_data = st.audio_input("Record your voice", key="voice_recorder")
        if audio_data:
            st.audio(audio_data)
            if st.button("🚀 Convert Recording to Blog", type="primary", key="voice_process_mic"):
                with st.spinner("Saving recording..."):
                    fd, temp_path = tempfile.mkstemp(suffix=".wav")
                    with os.fdopen(fd, 'wb') as f:
                        f.write(audio_data.getvalue())
                    audio_path = temp_path
    except Exception:
        st.warning(
            "⚠️ Microphone recording requires Streamlit 1.33+. "
            "Please upload an audio file instead, or update Streamlit."
        )

# ── Processing ───────────────────────────────────────────
if audio_path and os.path.exists(audio_path):
    st.markdown("---")
    st.markdown("### ⚙️ Processing Pipeline")

    # Step 1: Transcribe
    with st.spinner("🎤 Transcribing your voice..."):
        start = time.time()
        try:
            from src.transcriber import transcribe_audio
            result = transcribe_audio(audio_path)
            transcript = result["text"]
            t_time = time.time() - start
            st.success(f"✅ Transcription complete in {t_time:.1f}s")

            with st.expander("📜 Your Transcript"):
                st.write(transcript)
        except Exception as e:
            st.error(f"❌ Transcription failed: {e}")
            transcript = None

    # Step 2: Generate
    if transcript:
        with st.spinner("✍️ Generating blog post..."):
            start = time.time()
            try:
                from src.generator import generate_blog
                blog = generate_blog(
                    transcript,
                    language=v_language,
                    tone=v_tone,
                    content_format=v_format,
                )
                g_time = time.time() - start
                st.success(f"✅ Blog generated in {g_time:.1f}s!")
            except Exception as e:
                st.error(f"❌ Generation failed: {e}")
                blog = None

        if blog:
            st.markdown("---")
            st.markdown("### 📝 Your Blog Post")
            st.markdown(blog)

            ac1, ac2, ac3 = st.columns(3)
            with ac1:
                st.download_button("📥 Download", data=blog, file_name="voice_blog.md",
                                   mime="text/markdown", key="voice_dl")
            with ac2:
                if st.button("💾 Save to History", key="voice_save"):
                    import re
                    tm = re.search(r'^#\s+(.+)$', blog, re.MULTILINE)
                    title = tm.group(1) if tm else "Voice Blog"
                    save_to_history(title, blog, source="voice", language=v_language)
                    st.success("Saved!")
            with ac3:
                if st.button("🔊 Listen to Blog", key="voice_listen"):
                    try:
                        from src.tts_engine import text_to_speech
                        with st.spinner("Generating audio..."):
                            audio_out = text_to_speech(blog, language=v_language)
                            with open(audio_out, "rb") as f:
                                st.audio(f.read(), format="audio/mp3")
                    except Exception as e:
                        st.error(f"TTS failed: {e}")

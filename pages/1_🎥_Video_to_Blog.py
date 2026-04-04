"""
🎥 Video to Blog — Core feature page.
Convert YouTube videos or local files into structured blog posts.
"""

import streamlit as st
import os
import sys
import tempfile
import time

# Add parent dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Lazy imports for heavy ML modules — avoids crash if deps not yet installed
from src.translator import get_supported_languages
from src.tone_engine import get_tone_profiles, get_audience_levels, get_content_formats
from src.storage import save_to_history, save_draft
from src.version_manager import create_version

st.set_page_config(page_title="Video to Blog — BlogForge AI", page_icon="🎥", layout="wide")

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', sans-serif !important; }

    .pipeline-step {
        background: rgba(17, 24, 39, 0.5);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
    }
    .pipeline-step.active {
        border-color: #8b5cf6;
        box-shadow: 0 4px 20px rgba(139, 92, 246, 0.2);
    }
    .pipeline-step.done {
        border-color: #10b981;
    }
    .step-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 12px;
        font-weight: 600;
    }
    .step-active { background: rgba(139, 92, 246, 0.2); color: #a78bfa; }
    .step-done { background: rgba(16, 185, 129, 0.2); color: #34d399; }

    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ───────────────────────────────────────────────
st.markdown("""
<div style="text-align: center; margin-bottom: 24px;">
    <h1 style="background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
       -webkit-background-clip: text; -webkit-text-fill-color: transparent;
       background-clip: text; font-size: 36px;">
        🎥 Video to Blog Generator
    </h1>
    <p style="color: #94a3b8;">Convert any video into a beautifully structured blog post</p>
</div>
""", unsafe_allow_html=True)

# ── Configuration Panel ──────────────────────────────────
with st.expander("⚙️ Blog Configuration", expanded=True):
    c1, c2, c3 = st.columns(3)

    with c1:
        languages = get_supported_languages()
        language = st.selectbox(
            "🌍 Output Language",
            options=list(languages.keys()),
            format_func=lambda x: f"{languages[x]}",
            index=0, key="vtb_language"
        )

    with c2:
        tones = get_tone_profiles()
        tone = st.selectbox(
            "🎭 Writing Tone",
            options=list(tones.keys()),
            format_func=lambda x: f"{tones[x]['icon']} {tones[x]['name']}",
            index=1, key="vtb_tone"
        )

    with c3:
        formats = get_content_formats()
        content_format = st.selectbox(
            "📄 Content Format",
            options=list(formats.keys()),
            format_func=lambda x: f"{formats[x]['icon']} {formats[x]['name']}",
            index=0, key="vtb_format"
        )

    c4, c5 = st.columns(2)
    with c4:
        levels = get_audience_levels()
        audience = st.selectbox(
            "👥 Target Audience",
            options=list(levels.keys()),
            format_func=lambda x: f"{levels[x]['icon']} {levels[x]['name']}",
            index=1, key="vtb_audience"
        )

    with c5:
        keywords_input = st.text_input(
            "🔑 SEO Keywords (comma-separated)",
            placeholder="e.g., machine learning, AI, tutorial",
            key="vtb_keywords"
        )
        keywords = [k.strip() for k in keywords_input.split(",") if k.strip()] if keywords_input else None


# ── Input Source ─────────────────────────────────────────
st.markdown("### 📥 Input Source")
input_type = st.radio(
    "Select input:",
    ["YouTube URL", "Local Video/Audio File"],
    horizontal=True, key="vtb_input_type"
)

audio_path = None

if input_type == "YouTube URL":
    url = st.text_input(
        "Enter YouTube URL",
        placeholder="https://youtu.be/... or https://youtube.com/watch?v=...",
        key="vtb_url"
    )

    with st.expander("🍪 YouTube Cookie Settings"):
        st.markdown(
            "YouTube may block automated downloads. Upload a `cookies.txt` file "
            "exported from your browser.\n\n"
            "**How to get it:**\n"
            "1. Install [Get cookies.txt LOCALLY](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc)\n"
            "2. Visit [youtube.com](https://youtube.com) (logged in)\n"
            "3. Click extension → Export → save as `cookies.txt`\n"
            "4. Upload below"
        )
        cookie_upload = st.file_uploader("Upload cookies.txt", type=["txt"], key="vtb_cookies")
        browser = st.selectbox(
            "Or try browser cookies:",
            ["edge", "chrome", "firefox", "brave", "(skip)"],
            index=0, key="vtb_browser"
        )

    cookies_path = None
    if cookie_upload is not None:
        fd, cookies_path = tempfile.mkstemp(suffix=".txt")
        with os.fdopen(fd, 'wb') as f:
            f.write(cookie_upload.getvalue())

    process_btn = st.button("🚀 Generate Blog from Video", type="primary", key="vtb_process_yt")

    if process_btn and url:
        with st.spinner("Downloading audio from YouTube..."):
            try:
                from src.downloader import download_youtube_audio
                audio_path = download_youtube_audio(
                    url,
                    browser=browser if browser != "(skip)" else None,
                    cookies_file_path=cookies_path
                )
                st.success("✅ Download complete!")
            except Exception as e:
                st.error(f"❌ Download failed: {e}")
    elif process_btn:
        st.warning("Please enter a YouTube URL.")

else:
    uploaded_file = st.file_uploader(
        "Upload Video/Audio File",
        type=["mp4", "mp3", "wav", "m4a", "webm", "ogg"],
        key="vtb_file"
    )
    if uploaded_file is not None:
        process_btn = st.button("🚀 Generate Blog from File", type="primary", key="vtb_process_file")
        if process_btn:
            with st.spinner("Saving file..."):
                fd, temp_path = tempfile.mkstemp(suffix="." + uploaded_file.name.split('.')[-1])
                with os.fdopen(fd, 'wb') as f:
                    f.write(uploaded_file.getvalue())
                audio_path = temp_path
                st.success("✅ File ready!")


# ── Processing Pipeline ──────────────────────────────────
if audio_path and os.path.exists(audio_path):
    st.markdown("---")
    st.markdown("### ⚙️ AI Processing Pipeline")

    # Step 1: Transcription
    st.markdown("""
    <div class="pipeline-step active">
        <span class="step-badge step-active">⏳ PROCESSING</span>
        <strong style="margin-left: 8px;">Step 1: Transcription</strong>
        <span style="color: #94a3b8; font-size: 13px;"> — faster-whisper (local)</span>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("Transcribing locally..."):
        start_time = time.time()
        try:
            from src.transcriber import transcribe_audio
            # Map output language to Whisper language hint for better accuracy
            whisper_lang = language if language != "en" else None
            result = transcribe_audio(audio_path, language=whisper_lang)
            transcript = result["text"]
            detected_lang = result["language"]
            t_time = time.time() - start_time
            st.success(f"✅ Transcription complete in {t_time:.1f}s — Detected language: **{detected_lang}**")

            # Show quality warning if transcript validation failed
            if result.get("quality_warning"):
                st.warning(
                    f"⚠️ Transcript quality issue: {result['quality_warning']}\n\n"
                    "**Tip:** For Tamil/Hindi videos, the transcription may need a larger "
                    "Whisper model. The system auto-retried with a bigger model, but "
                    "results may still be imperfect for heavily accented or noisy audio."
                )

            with st.expander("📜 View Raw Transcript"):
                st.write(transcript)
                st.caption(f"Duration: {result.get('duration_seconds', 0):.0f}s | Words: {len(transcript.split())}")
        except Exception as e:
            st.error(f"❌ Transcription failed: {e}")
            transcript = None

    # Step 2: Blog Generation
    if transcript:
        st.markdown("""
        <div class="pipeline-step active">
            <span class="step-badge step-active">⏳ PROCESSING</span>
            <strong style="margin-left: 8px;">Step 2: Blog Generation</strong>
            <span style="color: #94a3b8; font-size: 13px;"> — Gemini AI (BART fallback)</span>
        </div>
        """, unsafe_allow_html=True)

        with st.spinner("Generating blog post with AI..."):
            start_time = time.time()
            try:
                from src.generator import generate_blog
                blog_content = generate_blog(
                    transcript,
                    language=language,
                    tone=tone,
                    content_format=content_format,
                    audience=audience,
                    keywords=keywords,
                )
                g_time = time.time() - start_time
                st.success(f"✅ Blog generated in {g_time:.1f}s!")
                # Store in session state so it persists across button clicks
                st.session_state["vtb_blog"] = blog_content
                st.session_state["vtb_lang_saved"] = language
                st.session_state["vtb_tone_saved"] = tone
                st.session_state["vtb_format_saved"] = content_format
                st.session_state["vtb_kw_saved"] = keywords
            except Exception as e:
                st.error(f"❌ Generation failed: {e}")


# ── Display Blog from Session State ──────────────────────
# This section ALWAYS shows if there's a blog in session state,
# even after button clicks cause a page rerun.

if "vtb_blog" in st.session_state and st.session_state["vtb_blog"]:
    blog_content = st.session_state["vtb_blog"]
    blog_lang = st.session_state.get("vtb_lang_saved", "en")
    blog_kw = st.session_state.get("vtb_kw_saved", None)

    st.markdown("""
    <div class="pipeline-step done">
        <span class="step-badge step-done">✅ COMPLETE</span>
        <strong style="margin-left: 8px;">Your Blog is Ready!</strong>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📝 Generated Blog Post")
    st.markdown(blog_content)

    # ── Action Buttons ────────────────────────────────
    st.markdown("---")
    st.markdown("### 💾 Actions")
    act1, act2, act3, act4 = st.columns(4)

    with act1:
        st.download_button("📥 Download (Markdown)", data=blog_content,
                           file_name="blog_post.md", mime="text/markdown", key="vtb_dl_md")

    with act2:
        if st.button("💾 Save to History", key="vtb_save_hist"):
            import re
            title_match = re.search(r'^#\s+(.+)$', blog_content, re.MULTILINE)
            title = title_match.group(1) if title_match else "Untitled Blog"
            entry_id = save_to_history(
                title, blog_content, source="video", language=blog_lang,
                metadata={"tone": st.session_state.get("vtb_tone_saved", ""),
                          "format": st.session_state.get("vtb_format_saved", "")}
            )
            st.success(f"✅ Saved to history! (ID: {entry_id})")

    with act3:
        if st.button("📋 Save as Draft", key="vtb_save_draft"):
            import re
            title_match = re.search(r'^#\s+(.+)$', blog_content, re.MULTILINE)
            title = title_match.group(1) if title_match else "Untitled Draft"
            draft_id = save_draft(title, blog_content)
            st.success(f"✅ Draft saved! (ID: {draft_id})")

    with act4:
        if st.button("🔊 Convert to Audio", key="vtb_to_audio"):
            try:
                from src.tts_engine import text_to_speech
                with st.spinner("Generating audio..."):
                    audio_file = text_to_speech(blog_content, language=blog_lang)
                    with open(audio_file, "rb") as f:
                        st.audio(f.read(), format="audio/mp3")
                    st.success("🔊 Audio generated!")
            except Exception as e:
                st.error(f"TTS failed: {e}")

    # ── Quick SEO ─────────────────────────────────────
    with st.expander("📊 Quick SEO Analysis"):
        try:
            from src.seo_engine import calculate_seo_score
            import re
            title_match = re.search(r'^#\s+(.+)$', blog_content, re.MULTILINE)
            title = title_match.group(1) if title_match else ""
            seo = calculate_seo_score(blog_content, title=title, target_keywords=blog_kw)
            sc1, sc2, sc3 = st.columns(3)
            sc1.metric("SEO Score", f"{seo['total_score']}/100")
            sc2.metric("Word Count", seo['word_count'])
            sc3.metric("Reading Time", f"{seo['reading_time_min']} min")
            for detail in seo["details"]:
                st.markdown(f"  {detail}")
        except Exception as e:
            st.caption(f"SEO analysis unavailable: {e}")

    # ── Translate ─────────────────────────────────────
    with st.expander("🌍 Translate to Another Language"):
        target_lang = st.selectbox(
            "Translate to:",
            options=[k for k in languages.keys() if k != blog_lang],
            format_func=lambda x: languages[x],
            key="vtb_translate_target"
        )
        if st.button("🌐 Translate Now", key="vtb_translate_btn"):
            try:
                from src.translator import translate
                with st.spinner(f"Translating to {languages[target_lang]}..."):
                    translated = translate(blog_content, blog_lang, target_lang)
                    st.markdown(translated)
                    st.download_button(
                        f"📥 Download {languages[target_lang]} Version",
                        data=translated, file_name=f"blog_{target_lang}.md",
                        mime="text/markdown", key="vtb_dl_translated"
                    )
            except Exception as e:
                st.error(f"Translation failed: {e}")

    # ── Clear ─────────────────────────────────────────
    if st.button("🗑️ Clear Blog & Start Over", key="vtb_clear"):
        del st.session_state["vtb_blog"]
        st.rerun()

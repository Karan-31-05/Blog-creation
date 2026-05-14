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
    <p style="color: #94a3b8;">Convert any video into blog posts, Instagram captions & LinkedIn posts</p>
</div>
""", unsafe_allow_html=True)

# ── Configuration Panel ──────────────────────────────────
with st.expander("⚙️ Content Configuration", expanded=True):
    # Output type selector
    OUTPUT_TYPES = {
        "blog": "📝 Blog Post",
        "instagram": "📸 Instagram Caption",
        "linkedin": "💼 LinkedIn Post",
    }
    output_types = st.multiselect(
        "🎯 What to Generate",
        options=list(OUTPUT_TYPES.keys()),
        default=["blog"],
        format_func=lambda x: OUTPUT_TYPES[x],
        key="vtb_output_types",
        help="Select one or more output types. You can generate all at once!"
    )
    if not output_types:
        output_types = ["blog"]  # fallback default

    c1, c2, c3 = st.columns(3)

    with c1:
        # Only English and Tamil are supported
        SUPPORTED_LANGUAGES = {"en": "🇬🇧 English", "ta": "🇮🇳 Tamil"}
        language = st.selectbox(
            "🌍 Video Language",
            options=list(SUPPORTED_LANGUAGES.keys()),
            format_func=lambda x: SUPPORTED_LANGUAGES[x],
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
            index=0, key="vtb_format",
            disabled="blog" not in output_types,
            help="Applies to blog post generation only"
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

    # ── Word Limits for Social Posts ──
    if "instagram" in output_types:
        st.markdown("##### 📸 Instagram Word Limits")
        ig_wl1, ig_wl2 = st.columns(2)
        with ig_wl1:
            ig_min_words = st.number_input(
                "Min words", min_value=0, value=0, step=10,
                key="vtb_ig_min_words",
                help="Set to 0 for no minimum limit"
            )
        with ig_wl2:
            ig_max_words = st.number_input(
                "Max words", min_value=0, value=0, step=10,
                key="vtb_ig_max_words",
                help="Set to 0 for no maximum limit"
            )
    else:
        ig_min_words, ig_max_words = 0, 0

    if "linkedin" in output_types:
        st.markdown("##### 💼 LinkedIn Word Limits")
        li_wl1, li_wl2 = st.columns(2)
        with li_wl1:
            li_min_words = st.number_input(
                "Min words", min_value=0, value=0, step=10,
                key="vtb_li_min_words",
                help="Set to 0 for no minimum limit"
            )
        with li_wl2:
            li_max_words = st.number_input(
                "Max words", min_value=0, value=0, step=10,
                key="vtb_li_max_words",
                help="Set to 0 for no maximum limit"
            )
    else:
        li_min_words, li_max_words = 0, 0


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

    _label = "🚀 Generate from Video"
    process_btn = st.button(_label, type="primary", key="vtb_process_yt")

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
        process_btn = st.button("🚀 Generate from File", type="primary", key="vtb_process_file")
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
            # Always pass language hint — forces Whisper to use the right language
            # (prevents Tamil being misidentified as Telugu)
            result = transcribe_audio(audio_path, language=language)
            transcript = result["text"]
            detected_lang = result["language"]
            t_time = time.time() - start_time

            # ── Language validation — only English and Tamil supported ──
            SUPPORTED_LANGS = {"en": "English", "ta": "Tamil"}
            if detected_lang not in SUPPORTED_LANGS:
                st.error(
                    f"❌ Unsupported language detected: **'{detected_lang}'**. "
                    f"This app only supports **English** and **Tamil** videos. "
                    f"Please upload a video in one of these languages."
                )
                st.stop()

            # Warn if detected language doesn't match what user selected
            if detected_lang != language:
                selected_name = {"en": "English", "ta": "Tamil"}.get(language, language)
                detected_name = {"en": "English", "ta": "Tamil"}.get(detected_lang, detected_lang)
                st.warning(
                    f"⚠️ You selected **{selected_name}** but Whisper detected **{detected_name}**. "
                    f"Proceeding with detected language: **{detected_name}**."
                )
                language = detected_lang  # use what was actually detected

            st.success(f"✅ Transcription complete in {t_time:.1f}s — Language: **{'Tamil 🇮🇳' if detected_lang == 'ta' else 'English 🇬🇧'}**")

            # Show quality warning if transcript validation failed
            if result.get("quality_warning"):
                st.warning(
                    f"⚠️ Transcript quality issue: {result['quality_warning']}\n\n"
                    "The system auto-retried with a larger Whisper model. "
                    "Results may still be imperfect for heavily accented or noisy audio."
                )

        except st.StopException:
            raise  # let st.stop() propagate
        except Exception as e:
            st.error(f"❌ Transcription failed: {e}")
            transcript = None

    # Step 2: Content Generation
    if transcript:
        gen_labels = []
        if "blog" in output_types:
            gen_labels.append("Blog")
        if "instagram" in output_types:
            gen_labels.append("Instagram Caption")
        if "linkedin" in output_types:
            gen_labels.append("LinkedIn Post")
        gen_label_str = ", ".join(gen_labels)

        st.markdown(f"""
        <div class="pipeline-step active">
            <span class="step-badge step-active">⏳ PROCESSING</span>
            <strong style="margin-left: 8px;">Step 2: Content Generation</strong>
            <span style="color: #94a3b8; font-size: 13px;"> — {gen_label_str}</span>
        </div>
        """, unsafe_allow_html=True)

        # Save common session state
        st.session_state["vtb_lang_saved"] = language
        st.session_state["vtb_tone_saved"] = tone
        st.session_state["vtb_format_saved"] = content_format
        st.session_state["vtb_kw_saved"] = keywords
        st.session_state["vtb_output_types_saved"] = output_types

        # ── Generate Blog ──
        if "blog" in output_types:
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
                    st.session_state["vtb_blog"] = blog_content
                except Exception as e:
                    st.error(f"❌ Blog generation failed: {e}")

        # ── Generate Instagram Caption ──
        if "instagram" in output_types:
            with st.spinner("✨ Crafting Instagram caption..."):
                start_time = time.time()
                try:
                    from src.generator import generate_social_post
                    ig_caption = generate_social_post(
                        transcript, platform="instagram",
                        language=language, tone=tone, keywords=keywords,
                        min_words=ig_min_words or None,
                        max_words=ig_max_words or None,
                    )
                    g_time = time.time() - start_time
                    st.success(f"✅ Instagram caption ready in {g_time:.1f}s!")
                    st.session_state["vtb_instagram"] = ig_caption
                except Exception as e:
                    st.error(f"❌ Instagram caption failed: {e}")

        # ── Generate LinkedIn Post ──
        if "linkedin" in output_types:
            with st.spinner("💼 Writing LinkedIn post..."):
                start_time = time.time()
                try:
                    from src.generator import generate_social_post
                    li_post = generate_social_post(
                        transcript, platform="linkedin",
                        language=language, tone=tone, keywords=keywords,
                        min_words=li_min_words or None,
                        max_words=li_max_words or None,
                    )
                    g_time = time.time() - start_time
                    st.success(f"✅ LinkedIn post ready in {g_time:.1f}s!")
                    st.session_state["vtb_linkedin"] = li_post
                except Exception as e:
                    st.error(f"❌ LinkedIn post failed: {e}")


# ── Display Generated Content from Session State ────────
# These sections ALWAYS show if there's content in session state,
# even after button clicks cause a page rerun.

_has_any_content = any(
    k in st.session_state and st.session_state[k]
    for k in ["vtb_blog", "vtb_instagram", "vtb_linkedin"]
)

if _has_any_content:
    blog_lang = st.session_state.get("vtb_lang_saved", "en")
    blog_kw = st.session_state.get("vtb_kw_saved", None)

    st.markdown("""
    <div class="pipeline-step done">
        <span class="step-badge step-done">✅ COMPLETE</span>
        <strong style="margin-left: 8px;">Your Content is Ready!</strong>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════
    # ── Blog Post Section ─────────────────────────────
    # ══════════════════════════════════════════════════
    if "vtb_blog" in st.session_state and st.session_state["vtb_blog"]:
        blog_content = st.session_state["vtb_blog"]

        st.markdown("---")
        st.markdown("### 📝 Generated Blog Post")
        st.markdown(blog_content)

        # ── Action Buttons ────────────────────────────────
        st.markdown("---")
        st.markdown("### 💾 Blog Actions")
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
        other_lang = "ta" if blog_lang == "en" else "en"
        other_lang_name = "Tamil 🇮🇳" if other_lang == "ta" else "English 🇬🇧"
        with st.expander(f"🌍 Translate to {other_lang_name}"):
            if st.button(f"🌐 Translate to {other_lang_name}", key="vtb_translate_btn"):
                try:
                    from src.translator import translate
                    with st.spinner(f"Translating to {other_lang_name}..."):
                        translated = translate(blog_content, blog_lang, other_lang)
                        st.markdown(translated)
                        st.download_button(
                            f"📥 Download {other_lang_name} Version",
                            data=translated, file_name=f"blog_{other_lang}.md",
                            mime="text/markdown", key="vtb_dl_translated"
                        )
                except Exception as e:
                    st.error(f"Translation failed: {e}")

    # ══════════════════════════════════════════════════
    # ── Instagram Caption Section ─────────────────────
    # ══════════════════════════════════════════════════
    if "vtb_instagram" in st.session_state and st.session_state["vtb_instagram"]:
        ig_caption = st.session_state["vtb_instagram"]

        st.markdown("---")
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
            <span style="font-size: 28px;">📸</span>
            <h3 style="margin: 0; background: linear-gradient(135deg, #f09433, #e6683c, #dc2743, #cc2366, #bc1888);
               -webkit-background-clip: text; -webkit-text-fill-color: transparent;
               background-clip: text;">Instagram Caption</h3>
        </div>
        """, unsafe_allow_html=True)

        # Display in a styled text area for easy copying
        st.text_area(
            "Your Instagram Caption (copy from here):",
            value=ig_caption,
            height=250,
            key="vtb_ig_display",
            label_visibility="collapsed"
        )

        ig_col1, ig_col2 = st.columns(2)
        with ig_col1:
            st.download_button(
                "📥 Download Caption (.txt)",
                data=ig_caption,
                file_name="instagram_caption.txt",
                mime="text/plain",
                key="vtb_dl_ig"
            )
        with ig_col2:
            char_count = len(ig_caption)
            color = "#10b981" if char_count <= 2200 else "#ef4444"
            st.markdown(
                f"<p style='color: {color}; font-size: 13px; margin-top: 8px;'>"
                f"📏 {char_count}/2,200 characters</p>",
                unsafe_allow_html=True
            )

    # ══════════════════════════════════════════════════
    # ── LinkedIn Post Section ─────────────────────────
    # ══════════════════════════════════════════════════
    if "vtb_linkedin" in st.session_state and st.session_state["vtb_linkedin"]:
        li_post = st.session_state["vtb_linkedin"]

        st.markdown("---")
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
            <span style="font-size: 28px;">💼</span>
            <h3 style="margin: 0; color: #0a66c2;">LinkedIn Post</h3>
        </div>
        """, unsafe_allow_html=True)

        # Display in a styled text area for easy copying
        st.text_area(
            "Your LinkedIn Post (copy from here):",
            value=li_post,
            height=250,
            key="vtb_li_display",
            label_visibility="collapsed"
        )

        li_col1, li_col2 = st.columns(2)
        with li_col1:
            st.download_button(
                "📥 Download Post (.txt)",
                data=li_post,
                file_name="linkedin_post.txt",
                mime="text/plain",
                key="vtb_dl_li"
            )
        with li_col2:
            char_count = len(li_post)
            color = "#10b981" if char_count <= 3000 else "#ef4444"
            st.markdown(
                f"<p style='color: {color}; font-size: 13px; margin-top: 8px;'>"
                f"📏 {char_count}/3,000 characters</p>",
                unsafe_allow_html=True
            )

    # ── Clear All ─────────────────────────────────────
    st.markdown("---")
    if st.button("🗑️ Clear All & Start Over", key="vtb_clear"):
        for k in ["vtb_blog", "vtb_instagram", "vtb_linkedin"]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()

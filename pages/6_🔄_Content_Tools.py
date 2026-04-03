"""
🔄 Content Tools — Summarizer, Paraphraser, Platform Adapter, TTS, Translator.
"""

import streamlit as st
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.translator import get_supported_languages

st.set_page_config(page_title="Content Tools — BlogForge AI", page_icon="🔄", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', sans-serif !important; }
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important; border: none !important;
        border-radius: 12px !important; font-weight: 600 !important;
    }
    .tool-card {
        background: rgba(17, 24, 39, 0.5);
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 12px;
        padding: 16px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style="background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
   background-clip: text; font-size: 36px; text-align: center;">
    🔄 Content Tools
</h1>
<p style="color: #94a3b8; text-align: center;">Summarize, paraphrase, adapt, translate, and convert your content</p>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "✂️ Summarizer", "🔁 Paraphraser",
    "📱 Platform Adapter", "🌍 Translator",
    "🔊 Text-to-Speech", "🚫 Plagiarism Check"
])

# ── Tab 1: Summarizer ───────────────────────────────────
with tab1:
    st.markdown("### ✂️ Content Summarizer")
    st.markdown("*Condense long content into concise summaries with key points.*")

    sum_content = st.text_area("Paste content to summarize:", height=250, key="sum_content",
                               placeholder="Paste your long text here...")

    sc1, sc2 = st.columns(2)
    with sc1:
        sum_length = st.selectbox("Summary Length",
                                  ["brief", "medium", "detailed"],
                                  format_func=lambda x: {"brief": "📌 Brief (1-2 sentences)",
                                                         "medium": "📝 Medium (paragraph)",
                                                         "detailed": "📄 Detailed (2-3 paragraphs)"}[x],
                                  index=1, key="sum_length")
    with sc2:
        sum_method = st.selectbox("Method",
                                  ["auto", "llm", "bart"],
                                  format_func=lambda x: {"auto": "🤖 Auto (best available)",
                                                         "llm": "💎 Gemini AI", "bart": "🔧 Local BART"}[x],
                                  key="sum_method")

    col_sum, col_pts = st.columns(2)

    with col_sum:
        if st.button("✂️ Summarize", type="primary", key="sum_btn"):
            if sum_content:
                with st.spinner("Summarizing..."):
                    from src.summarizer import summarize
                    result = summarize(sum_content, length=sum_length, method=sum_method)
                    st.markdown("#### 📝 Summary")
                    st.markdown(result)
                    st.download_button("📥 Download", data=result, file_name="summary.txt",
                                       mime="text/plain", key="sum_dl")
            else:
                st.warning("Paste content first.")

    with col_pts:
        if st.button("📌 Extract Key Points", key="pts_btn"):
            if sum_content:
                with st.spinner("Extracting..."):
                    from src.summarizer import extract_key_points
                    points = extract_key_points(sum_content)
                    st.markdown("#### 🔑 Key Points")
                    for pt in points:
                        st.markdown(f"- {pt}")
            else:
                st.warning("Paste content first.")

# ── Tab 2: Paraphraser ──────────────────────────────────
with tab2:
    st.markdown("### 🔁 Content Paraphraser")
    st.markdown("*Rewrite content to express the same ideas with fresh wording.*")

    para_content = st.text_area("Paste content to paraphrase:", height=250, key="para_content")

    para_style = st.selectbox(
        "Rewriting Style",
        ["standard", "creative", "simplified", "expanded"],
        format_func=lambda x: {
            "standard": "📝 Standard — Same complexity, different wording",
            "creative": "✨ Creative — Vivid, unique expressions",
            "simplified": "🌱 Simplified — Easier vocabulary",
            "expanded": "📚 Expanded — More detail and examples",
        }[x],
        key="para_style"
    )

    if st.button("🔁 Paraphrase", type="primary", key="para_btn"):
        if para_content:
            with st.spinner("Rewriting..."):
                from src.plagiarism_checker import paraphrase
                result = paraphrase(para_content, style=para_style)
                st.markdown("#### ✅ Paraphrased Version")
                st.markdown(result)
                st.download_button("📥 Download", data=result, file_name="paraphrased.txt",
                                   mime="text/plain", key="para_dl")
        else:
            st.warning("Paste content first.")

# ── Tab 3: Platform Adapter ─────────────────────────────
with tab3:
    st.markdown("### 📱 Multi-Platform Content Adapter")
    st.markdown("*Convert your blog into Twitter threads, LinkedIn posts, and more.*")

    adapt_content = st.text_area("Paste your blog content:", height=250, key="adapt_content")

    adapt_type = st.selectbox(
        "Convert to:",
        ["twitter", "linkedin", "summary_card", "newsletter"],
        format_func=lambda x: {
            "twitter": "🐦 Twitter/X Thread",
            "linkedin": "💼 LinkedIn Post",
            "summary_card": "📇 Summary Card",
            "newsletter": "📬 Email Newsletter",
        }[x],
        key="adapt_type"
    )

    if st.button("🔄 Convert", type="primary", key="adapt_btn"):
        if adapt_content:
            with st.spinner("Converting..."):
                from src.content_adapter import (
                    blog_to_twitter_thread, blog_to_linkedin,
                    blog_to_summary_card, blog_to_email_newsletter
                )

                if adapt_type == "twitter":
                    tweets = blog_to_twitter_thread(adapt_content)
                    st.markdown("#### 🐦 Twitter Thread")
                    for i, tweet in enumerate(tweets):
                        st.markdown(f"""
                        <div class="tool-card" style="margin-bottom: 8px;">
                            <div style="font-size: 12px; color: #94a3b8; margin-bottom: 4px;">
                                Tweet {i+1} ({len(tweet)} chars)
                            </div>
                            {tweet}
                        </div>
                        """, unsafe_allow_html=True)

                elif adapt_type == "linkedin":
                    post = blog_to_linkedin(adapt_content)
                    st.markdown("#### 💼 LinkedIn Post")
                    st.markdown(post)
                    st.caption(f"Length: {len(post)} characters")

                elif adapt_type == "summary_card":
                    card = blog_to_summary_card(adapt_content)
                    st.markdown("#### 📇 Summary Card")
                    st.markdown(f"**{card.get('title', '')}**")
                    st.markdown(f"*{card.get('subtitle', '')}*")
                    st.markdown("**Key Points:**")
                    for pt in card.get("key_points", []):
                        st.markdown(f"- {pt}")
                    st.markdown(f"**CTA:** {card.get('cta', '')}")
                    st.markdown(f"**Tags:** {', '.join(card.get('tags', []))}")

                elif adapt_type == "newsletter":
                    newsletter = blog_to_email_newsletter(adapt_content)
                    st.markdown("#### 📬 Email Newsletter")
                    st.markdown(newsletter)
        else:
            st.warning("Paste your blog content first.")

# ── Tab 4: Translator ───────────────────────────────────
with tab4:
    st.markdown("### 🌍 Content Translator")
    st.markdown("*Translate your content between English, Tamil, and 10+ languages.*")

    trans_content = st.text_area("Paste content to translate:", height=250, key="trans_content")

    tc1, tc2 = st.columns(2)
    languages = get_supported_languages()
    with tc1:
        source_lang = st.selectbox("From:", list(languages.keys()),
                                   format_func=lambda x: languages[x], key="trans_from")
    with tc2:
        target_options = [k for k in languages.keys() if k != source_lang]
        target_lang = st.selectbox("To:", target_options,
                                   format_func=lambda x: languages[x], key="trans_to")

    if st.button("🌐 Translate", type="primary", key="trans_btn"):
        if trans_content:
            with st.spinner(f"Translating to {languages[target_lang]}..."):
                from src.translator import translate
                result = translate(trans_content, source_lang, target_lang)
                st.markdown(f"#### 🌐 {languages[target_lang]} Translation")
                st.markdown(result)
                st.download_button("📥 Download",
                                   data=result,
                                   file_name=f"translated_{target_lang}.md",
                                   mime="text/markdown",
                                   key="trans_dl")
        else:
            st.warning("Paste content first.")

# ── Tab 5: Text-to-Speech ───────────────────────────────
with tab5:
    st.markdown("### 🔊 Text-to-Speech")
    st.markdown("*Convert any text into a downloadable audio file (podcast-style).*")

    tts_content = st.text_area("Enter text to convert:", height=250, key="tts_content")

    tts1, tts2 = st.columns(2)
    with tts1:
        from src.tts_engine import get_supported_tts_languages
        tts_langs = get_supported_tts_languages()
        tts_lang = st.selectbox("Language:", list(tts_langs.keys()),
                                format_func=lambda x: tts_langs[x], key="tts_lang")
    with tts2:
        tts_slow = st.checkbox("🐢 Slow speech", key="tts_slow")

    if st.button("🔊 Generate Audio", type="primary", key="tts_btn"):
        if tts_content:
            with st.spinner("Generating audio..."):
                try:
                    from src.tts_engine import text_to_speech
                    audio_path = text_to_speech(tts_content, language=tts_lang, slow=tts_slow)
                    with open(audio_path, "rb") as f:
                        audio_bytes = f.read()
                    st.audio(audio_bytes, format="audio/mp3")
                    st.download_button("📥 Download MP3", data=audio_bytes,
                                       file_name="blog_audio.mp3", mime="audio/mpeg",
                                       key="tts_dl")
                    st.success("✅ Audio generated!")
                except Exception as e:
                    st.error(f"❌ TTS failed: {e}")
        else:
            st.warning("Enter text first.")

# ── Tab 6: Plagiarism Check ──────────────────────────────
with tab6:
    st.markdown("### 🚫 Plagiarism & Uniqueness Check")
    st.markdown("*Analyze your content for duplicate phrases and repetitive patterns.*")

    plag_content = st.text_area("Paste content to check:", height=250, key="plag_content")

    if st.button("🔍 Check Uniqueness", type="primary", key="plag_btn"):
        if plag_content:
            with st.spinner("Analyzing..."):
                from src.plagiarism_checker import check_uniqueness

                result = check_uniqueness(plag_content)

                score = result["uniqueness_score"]
                score_bg = "#10b981" if score >= 80 else "#f59e0b" if score >= 50 else "#ef4444"

                st.markdown(f"""
                <div style="text-align: center; margin: 20px 0;">
                    <div style="width: 120px; height: 120px; border-radius: 50%;
                         background: {score_bg}; display: flex; align-items: center;
                         justify-content: center; margin: 0 auto; font-size: 32px;
                         font-weight: 800; color: white;">{score:.0f}%</div>
                    <p style="margin-top: 8px; font-size: 16px;">{result['rating']}</p>
                </div>
                """, unsafe_allow_html=True)

                pc1, pc2 = st.columns(2)
                pc1.metric("Total Sentences", result["total_sentences"])
                pc2.metric("Unique Sentences", result["unique_sentences"])

                if result.get("duplicate_sentences"):
                    st.markdown("#### ⚠️ Duplicate Sentences")
                    for dup in result["duplicate_sentences"]:
                        st.markdown(f"- *{dup}*")

                if result.get("repeated_phrases"):
                    st.markdown("#### 🔁 Overused Phrases")
                    for phrase in result["repeated_phrases"]:
                        st.markdown(f"- `{phrase}`")
        else:
            st.warning("Paste content first.")

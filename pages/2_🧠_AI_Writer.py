"""
🧠 AI Writer — Topic generation, outline builder, and AI writing assistant.
"""

import streamlit as st
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.topic_generator import generate_topics, generate_outline, generate_blog_from_topic, get_niches
from src.tone_engine import get_tone_profiles, get_audience_levels, get_content_formats
from src.translator import get_supported_languages
from src.storage import save_to_history, save_draft

st.set_page_config(page_title="AI Writer — BlogForge AI", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', sans-serif !important; }
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important; border: none !important;
        border-radius: 12px !important; font-weight: 600 !important;
    }
    .topic-card {
        background: rgba(17, 24, 39, 0.5);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        transition: all 0.3s ease;
    }
    .topic-card:hover {
        border-color: #8b5cf6;
        box-shadow: 0 4px 20px rgba(139, 92, 246, 0.15);
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style="background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
   background-clip: text; font-size: 36px; text-align: center;">
    🧠 AI Writer
</h1>
<p style="color: #94a3b8; text-align: center;">Generate blogs from topics, get AI outlines, and chat with your writing assistant</p>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🤖 Topic Generator", "✍️ Write from Topic", "💬 AI Chat Assistant"])

# ── Tab 1: Topic Generator ───────────────────────────────
with tab1:
    st.markdown("### 💡 Discover Blog Ideas")

    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        niches = get_niches()
        niche = st.selectbox("🏷️ Select Niche", options=list(niches.keys()),
                             format_func=lambda x: f"{x.title()} — {niches[x][:30]}...",
                             key="ai_niche")
    with tc2:
        style = st.selectbox("📊 Topic Style",
                             ["trending", "evergreen", "controversial", "beginner", "advanced"],
                             key="ai_style")
    with tc3:
        count = st.slider("Number of ideas", 3, 15, 10, key="ai_count")

    if st.button("🎲 Generate Topic Ideas", type="primary", key="ai_gen_topics"):
        with st.spinner("Brainstorming blog ideas..."):
            topics = generate_topics(niche, count, style)

        if topics:
            for i, topic in enumerate(topics):
                difficulty_colors = {"beginner": "🟢", "intermediate": "🟡", "advanced": "🔴"}
                diff = topic.get("difficulty", "intermediate")
                color = difficulty_colors.get(diff, "⚪")

                st.markdown(f"""
                <div class="topic-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <strong style="font-size: 16px;">{i+1}. {topic.get('title', 'Untitled')}</strong>
                        <span style="font-size: 12px;">{color} {diff.title()}</span>
                    </div>
                    <p style="color: #94a3b8; font-size: 13px; margin-top: 4px;">
                        {topic.get('description', '')}
                    </p>
                </div>
                """, unsafe_allow_html=True)

            # Store topics for use in Tab 2
            st.session_state["generated_topics"] = topics
        else:
            st.warning("No topics generated. Check your API key.")

# ── Tab 2: Write from Topic ──────────────────────────────
with tab2:
    st.markdown("### ✍️ Generate a Full Blog Post")

    topic_input = st.text_input(
        "📝 Enter your blog topic",
        placeholder="e.g., How artificial intelligence is transforming healthcare",
        key="ai_topic_input"
    )

    # Quick pick from generated topics
    if "generated_topics" in st.session_state and st.session_state["generated_topics"]:
        topic_titles = [t.get("title", "") for t in st.session_state["generated_topics"]]
        picked = st.selectbox("Or pick from generated topics:", ["(type custom above)"] + topic_titles,
                              key="ai_picked_topic")
        if picked != "(type custom above)":
            topic_input = picked

    with st.expander("⚙️ Content Settings", expanded=True):
        wc1, wc2, wc3 = st.columns(3)
        with wc1:
            languages = get_supported_languages()
            w_language = st.selectbox("🌍 Language", list(languages.keys()),
                                     format_func=lambda x: languages[x], key="ai_w_lang")
        with wc2:
            tones = get_tone_profiles()
            w_tone = st.selectbox("🎭 Tone", list(tones.keys()),
                                  format_func=lambda x: f"{tones[x]['icon']} {tones[x]['name']}",
                                  index=1, key="ai_w_tone")
        with wc3:
            w_formats = get_content_formats()
            w_format = st.selectbox("📄 Format", list(w_formats.keys()),
                                    format_func=lambda x: f"{w_formats[x]['icon']} {w_formats[x]['name']}",
                                    key="ai_w_format")

        wc4, wc5 = st.columns(2)
        with wc4:
            levels = get_audience_levels()
            w_audience = st.selectbox("👥 Audience", list(levels.keys()),
                                      format_func=lambda x: f"{levels[x]['icon']} {levels[x]['name']}",
                                      index=1, key="ai_w_audience")
        with wc5:
            w_keywords = st.text_input("🔑 SEO Keywords (comma-separated)",
                                       placeholder="e.g., AI, healthcare, technology",
                                       key="ai_w_keywords")

    col_outline, col_blog = st.columns(2)

    with col_outline:
        if st.button("📋 Generate Outline", key="ai_gen_outline"):
            if topic_input:
                with st.spinner("Creating outline..."):
                    outline = generate_outline(topic_input)
                    st.session_state["ai_outline"] = outline
            else:
                st.warning("Enter a topic first!")

        if "ai_outline" in st.session_state:
            outline = st.session_state["ai_outline"]
            st.markdown(f"#### 📋 {outline.get('title', topic_input)}")
            if outline.get("introduction"):
                st.markdown(f"*{outline['introduction']}*")
            for section in outline.get("sections", []):
                st.markdown(f"**{section.get('heading', '')}**")
                for pt in section.get("points", []):
                    st.markdown(f"  - {pt}")

    with col_blog:
        if st.button("🚀 Generate Full Blog", type="primary", key="ai_gen_blog"):
            if topic_input:
                kw_list = [k.strip() for k in w_keywords.split(",") if k.strip()] if w_keywords else None
                with st.spinner("Writing your blog..."):
                    blog = generate_blog_from_topic(
                        topic_input, tone=w_tone, language=w_language,
                        audience=w_audience, format_type=w_format, keywords=kw_list
                    )
                    st.session_state["ai_generated_blog"] = blog
            else:
                st.warning("Enter a topic first!")

    if "ai_generated_blog" in st.session_state:
        st.markdown("---")
        st.markdown("### 📝 Generated Blog")
        st.markdown(st.session_state["ai_generated_blog"])

        ac1, ac2, ac3 = st.columns(3)
        with ac1:
            st.download_button("📥 Download", data=st.session_state["ai_generated_blog"],
                               file_name="ai_blog.md", mime="text/markdown", key="ai_dl")
        with ac2:
            if st.button("💾 Save to History", key="ai_save"):
                import re
                blog_text = st.session_state["ai_generated_blog"]
                title_match = re.search(r'^#\s+(.+)$', blog_text, re.MULTILINE)
                title = title_match.group(1) if title_match else topic_input
                save_to_history(title, blog_text, source="ai_writer", language=w_language)
                st.success("Saved!")
        with ac3:
            if st.button("📋 Save as Draft", key="ai_draft"):
                import re
                blog_text = st.session_state["ai_generated_blog"]
                title_match = re.search(r'^#\s+(.+)$', blog_text, re.MULTILINE)
                title = title_match.group(1) if title_match else topic_input
                save_draft(title, blog_text)
                st.success("Draft saved!")

# ── Tab 3: AI Chat Assistant ─────────────────────────────
with tab3:
    st.markdown("### 💬 Writing Assistant")
    st.markdown("*Ask the AI to help you write, improve, or modify your content.*")

    # Initialize chat history
    if "ai_chat_messages" not in st.session_state:
        st.session_state["ai_chat_messages"] = [
            {"role": "assistant", "content": "👋 Hi! I'm your AI writing assistant. I can help you:\n\n"
             "- 📝 Write blog sections\n- ✨ Improve paragraphs\n- 🎭 Change tone\n"
             "- 🔑 Add keywords\n- ✂️ Summarize content\n\nPaste your text and tell me what to do!"}
        ]

    # Display chat messages
    for msg in st.session_state["ai_chat_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    user_input = st.chat_input("Ask your AI assistant... (e.g., 'Improve this paragraph: ...')")
    if user_input:
        st.session_state["ai_chat_messages"].append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    from src.llm_client import chat
                    response = chat(
                        st.session_state["ai_chat_messages"],
                        "You are a helpful AI writing assistant specializing in blog content. "
                        "Be concise, helpful, and provide improved text when asked."
                    )
                    st.markdown(response)
                    st.session_state["ai_chat_messages"].append({"role": "assistant", "content": response})
                except Exception as e:
                    error_msg = f"⚠️ Error: {e}"
                    st.markdown(error_msg)
                    st.session_state["ai_chat_messages"].append({"role": "assistant", "content": error_msg})

    if st.button("🗑️ Clear Chat", key="ai_clear_chat"):
        st.session_state["ai_chat_messages"] = [st.session_state["ai_chat_messages"][0]]
        st.rerun()

"""
🔍 SEO Studio — Full SEO analysis, keyword tools, and meta generation.
"""

import streamlit as st
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.seo_engine import (
    calculate_seo_score, extract_keywords, calculate_readability,
    generate_meta_title, generate_meta_description, suggest_keywords, generate_headings
)

st.set_page_config(page_title="SEO Studio — BlogForge AI", page_icon="🔍", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', sans-serif !important; }
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important; border: none !important;
        border-radius: 12px !important; font-weight: 600 !important;
    }
    .seo-score-circle {
        width: 140px; height: 140px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 36px; font-weight: 800; color: white; margin: 0 auto;
    }
    .score-green { background: linear-gradient(135deg, #059669, #10b981); }
    .score-yellow { background: linear-gradient(135deg, #d97706, #f59e0b); }
    .score-red { background: linear-gradient(135deg, #dc2626, #ef4444); }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style="background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
   background-clip: text; font-size: 36px; text-align: center;">
    🔍 SEO Studio
</h1>
<p style="color: #94a3b8; text-align: center;">Analyze, optimize, and supercharge your content for search engines</p>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📊 SEO Analyzer", "🔑 Keyword Tools", "🏷️ Title & Meta Generator"])

# ── Tab 1: SEO Analyzer ─────────────────────────────────
with tab1:
    st.markdown("### 📊 Content SEO Analysis")

    content = st.text_area(
        "Paste your content (Markdown supported)",
        height=300,
        placeholder="Paste your blog post here...",
        key="seo_content"
    )

    sc1, sc2 = st.columns(2)
    with sc1:
        seo_title = st.text_input("📌 Blog Title", placeholder="Your blog title", key="seo_title")
    with sc2:
        seo_keywords = st.text_input("🔑 Target Keywords (comma-separated)",
                                     placeholder="keyword1, keyword2",
                                     key="seo_keywords")

    meta_desc = st.text_input("📝 Meta Description", placeholder="Your meta description (50-160 chars)",
                              key="seo_meta")

    if st.button("🔍 Analyze SEO", type="primary", key="seo_analyze"):
        if content:
            kw_list = [k.strip() for k in seo_keywords.split(",") if k.strip()] if seo_keywords else None

            seo_result = calculate_seo_score(content, title=seo_title, meta_desc=meta_desc,
                                             target_keywords=kw_list)

            # Score display
            score = seo_result["total_score"]
            score_class = "score-green" if score >= 70 else "score-yellow" if score >= 40 else "score-red"

            col_score, col_metrics = st.columns([1, 2])

            with col_score:
                st.markdown(f"""
                <div style="text-align: center;">
                    <div class="seo-score-circle {score_class}">{score}</div>
                    <p style="text-align: center; margin-top: 8px; color: #94a3b8;">SEO Score / 100</p>
                </div>
                """, unsafe_allow_html=True)

            with col_metrics:
                m1, m2, m3 = st.columns(3)
                m1.metric("📝 Word Count", seo_result['word_count'])
                m2.metric("⏱️ Read Time", f"{seo_result['reading_time_min']} min")
                readability = seo_result.get("readability", {})
                m3.metric("📖 Flesch Score", readability.get("flesch_ease", "N/A"))

                m4, m5, m6 = st.columns(3)
                scores = seo_result.get("scores", {})
                m4.metric("🏷️ Headings", f"{scores.get('headings', 0)}/15")
                m5.metric("🔑 Keywords", f"{scores.get('keywords', 0)}/25")
                m6.metric("📋 Meta", f"{scores.get('meta', 0)}/15")

            # Detail breakdown
            st.markdown("### 📋 Detailed Breakdown")
            for detail in seo_result.get("details", []):
                st.markdown(f"  {detail}")

            # Readability details
            st.markdown("### 📖 Readability Analysis")
            rc1, rc2, rc3 = st.columns(3)
            rc1.metric("Flesch Reading Ease", readability.get("flesch_ease", "N/A"))
            rc2.metric("Flesch-Kincaid Grade", readability.get("flesch_grade", "N/A"))
            rc3.metric("Gunning Fog Index", readability.get("gunning_fog", "N/A"))
            st.info(f"**Reading Level:** {readability.get('reading_level', 'N/A')}")

            # Keyword analysis
            st.markdown("### 🔑 Keyword Density")
            keywords_found = extract_keywords(content, top_n=10)
            if keywords_found:
                for kw in keywords_found:
                    col_kw, col_count, col_density = st.columns([3, 1, 1])
                    col_kw.markdown(f"**{kw['keyword']}**")
                    col_count.markdown(f"{kw['count']}×")
                    density = kw['density']
                    color = "🟢" if 0.5 <= density <= 3.0 else "🟡" if density < 0.5 else "🔴"
                    col_density.markdown(f"{color} {density}%")
        else:
            st.warning("Please paste your content first.")

# ── Tab 2: Keyword Tools ────────────────────────────────
with tab2:
    st.markdown("### 🔑 Keyword Research")

    kw_topic = st.text_input("Enter a topic to research keywords:",
                             placeholder="e.g., machine learning for beginners",
                             key="kw_topic")

    if st.button("🔍 Suggest Keywords", type="primary", key="kw_suggest"):
        if kw_topic:
            with st.spinner("Researching keywords..."):
                suggestions = suggest_keywords(kw_topic, count=15)
                if suggestions:
                    st.markdown("### 📋 Suggested Keywords")
                    for i, kw in enumerate(suggestions, 1):
                        st.markdown(f"**{i}.** {kw}")
                else:
                    st.warning("No keywords generated. Check your API key.")
        else:
            st.warning("Enter a topic first.")

    st.markdown("---")
    st.markdown("### 📊 Analyze Keyword Density")

    kw_content = st.text_area("Paste content to analyze:", height=200, key="kw_content")
    if st.button("📊 Extract Keywords", key="kw_extract"):
        if kw_content:
            keywords_found = extract_keywords(kw_content, top_n=15)
            if keywords_found:
                import plotly.express as px
                import pandas as pd

                df = pd.DataFrame(keywords_found)
                fig = px.bar(df, x="keyword", y="count", color="density",
                             title="Top Keywords by Frequency",
                             color_continuous_scale="Viridis")
                fig.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig, use_container_width=True)

# ── Tab 3: Title & Meta Generator ───────────────────────
with tab3:
    st.markdown("### 🏷️ Smart Title & Meta Generator")

    gen_content = st.text_area("Paste your content:", height=250, key="gen_content")

    gc1, gc2 = st.columns(2)
    with gc1:
        heading_style = st.selectbox("Title Style",
                                     ["professional", "clickbait", "question", "how-to", "listicle"],
                                     key="gen_style")

    with gc2:
        num_titles = st.slider("Number of titles", 3, 10, 5, key="gen_count")

    if st.button("✨ Generate Titles & Meta", type="primary", key="gen_titles"):
        if gen_content:
            with st.spinner("Generating..."):
                # Meta title
                meta_title = generate_meta_title(gen_content)
                if meta_title:
                    st.markdown("### 📌 Meta Title")
                    st.success(meta_title)
                    st.caption(f"Length: {len(meta_title)} chars (recommended: 50-60)")

                # Meta description
                meta_description = generate_meta_description(gen_content)
                if meta_description:
                    st.markdown("### 📝 Meta Description")
                    st.success(meta_description)
                    st.caption(f"Length: {len(meta_description)} chars (recommended: 120-155)")

                # Headings
                headings = generate_headings(gen_content, style=heading_style)
                if headings:
                    st.markdown("### 📑 Suggested Section Headings")
                    for i, h in enumerate(headings, 1):
                        st.markdown(f"**{i}.** {h}")
        else:
            st.warning("Paste your content first.")

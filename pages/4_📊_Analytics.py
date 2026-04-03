"""
📊 Analytics Dashboard — Content metrics, readability tracking, engagement prediction.
"""

import streamlit as st
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.analytics import analyze_content
from src.seo_engine import calculate_seo_score, extract_keywords
from src.storage import get_history

st.set_page_config(page_title="Analytics — BlogForge AI", page_icon="📊", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', sans-serif !important; }
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important; border: none !important;
        border-radius: 12px !important; font-weight: 600 !important;
    }
    .metric-card {
        background: rgba(17, 24, 39, 0.5);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .gauge-circle {
        width: 100px; height: 100px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 28px; font-weight: 800; color: white; margin: 0 auto 8px auto;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style="background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
   background-clip: text; font-size: 36px; text-align: center;">
    📊 Analytics Dashboard
</h1>
<p style="color: #94a3b8; text-align: center;">Track content performance, readability, and engagement potential</p>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📈 Content Analyzer", "📋 History Analytics"])

# ── Tab 1: Content Analyzer ─────────────────────────────
with tab1:
    content = st.text_area("Paste content to analyze:", height=250, key="analytics_content",
                           placeholder="Paste your blog post here for comprehensive analysis...")

    title = st.text_input("Blog title (optional):", key="analytics_title")

    if st.button("📊 Analyze Content", type="primary", key="analytics_run"):
        if content:
            with st.spinner("Analyzing..."):
                analysis = analyze_content(content, title)
                seo = calculate_seo_score(content, title=title)

            # ── Score Gauges ──────────────────
            st.markdown("### 🎯 Score Overview")
            g1, g2, g3, g4 = st.columns(4)

            # SEO Score
            seo_score = seo["total_score"]
            seo_class = "score-green" if seo_score >= 70 else "score-yellow" if seo_score >= 40 else "score-red"
            seo_bg = "#10b981" if seo_score >= 70 else "#f59e0b" if seo_score >= 40 else "#ef4444"
            with g1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="gauge-circle" style="background: {seo_bg};">{seo_score}</div>
                    <div style="font-weight: 600;">SEO Score</div>
                    <div style="color: #94a3b8; font-size: 12px;">out of 100</div>
                </div>
                """, unsafe_allow_html=True)

            # Readability
            flesch = analysis["readability"]["flesch_ease"]
            r_bg = "#10b981" if flesch >= 60 else "#f59e0b" if flesch >= 40 else "#ef4444"
            with g2:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="gauge-circle" style="background: {r_bg};">{flesch}</div>
                    <div style="font-weight: 600;">Readability</div>
                    <div style="color: #94a3b8; font-size: 12px;">Flesch Score</div>
                </div>
                """, unsafe_allow_html=True)

            # Engagement
            eng_score = analysis["engagement"]["total_score"]
            e_bg = "#10b981" if eng_score >= 60 else "#f59e0b" if eng_score >= 40 else "#ef4444"
            with g3:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="gauge-circle" style="background: {e_bg};">{eng_score}</div>
                    <div style="font-weight: 600;">Engagement</div>
                    <div style="color: #94a3b8; font-size: 12px;">{analysis['engagement']['rating']}</div>
                </div>
                """, unsafe_allow_html=True)

            # Content Grade
            grade = analysis["readability"]["flesch_grade"]
            gr_bg = "#10b981" if grade <= 10 else "#f59e0b" if grade <= 14 else "#ef4444"
            with g4:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="gauge-circle" style="background: {gr_bg};">{grade}</div>
                    <div style="font-weight: 600;">Grade Level</div>
                    <div style="color: #94a3b8; font-size: 12px;">Flesch-Kincaid</div>
                </div>
                """, unsafe_allow_html=True)

            # ── Content Stats ─────────────────
            st.markdown("### 📊 Content Statistics")
            stats = analysis["stats"]
            s1, s2, s3, s4 = st.columns(4)
            s1.metric("📝 Words", stats["word_count"])
            s2.metric("📃 Sentences", stats["sentence_count"])
            s3.metric("⏱️ Reading Time", f"{stats['reading_time_min']} min")
            s4.metric("🎤 Speaking Time", f"{stats['speaking_time_min']} min")

            s5, s6, s7, s8 = st.columns(4)
            s5.metric("📄 Paragraphs", stats["paragraph_count"])
            s6.metric("📑 Headings", stats["heading_count"])
            s7.metric("🔤 Characters", stats["character_count"])
            s8.metric("📏 Avg Word Length", f"{stats['avg_word_length']} chars")

            # ── Engagement Breakdown ──────────
            st.markdown("### 🎯 Engagement Breakdown")
            eng_scores = analysis["engagement"]["scores"]

            try:
                import plotly.graph_objects as go

                categories = list(eng_scores.keys())
                values = list(eng_scores.values())
                labels = [c.replace("_", " ").title() for c in categories]

                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=labels, y=values,
                    marker_color=["#8b5cf6", "#06b6d4", "#10b981", "#f59e0b"],
                    text=[f"{v}/25" for v in values],
                    textposition="outside"
                ))
                fig.update_layout(
                    title="Engagement Factor Scores (max 25 each)",
                    yaxis_range=[0, 30],
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    height=350,
                )
                st.plotly_chart(fig, use_container_width=True)
            except ImportError:
                for k, v in eng_scores.items():
                    st.progress(v / 25, text=f"{k.replace('_', ' ').title()}: {v}/25")

            # ── Keyword Analysis ──────────────
            st.markdown("### 🔑 Top Keywords")
            keywords = extract_keywords(content, top_n=10)
            if keywords:
                try:
                    import plotly.express as px
                    import pandas as pd

                    df = pd.DataFrame(keywords)
                    fig = px.bar(df, x="keyword", y="count",
                                 color="density",
                                 color_continuous_scale="Viridis",
                                 title="Keyword Frequency & Density")
                    fig.update_layout(
                        template="plotly_dark",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        height=350,
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except ImportError:
                    for kw in keywords:
                        st.markdown(f"- **{kw['keyword']}**: {kw['count']}× ({kw['density']}%)")

        else:
            st.warning("Please paste content to analyze.")

# ── Tab 2: History Analytics ─────────────────────────────
with tab2:
    st.markdown("### 📋 Content History Overview")

    history = get_history(limit=20)

    if history:
        try:
            import plotly.express as px
            import pandas as pd

            # Word count trend
            df = pd.DataFrame([{
                "title": h.get("title", "Untitled")[:30],
                "words": h.get("word_count", 0),
                "date": h.get("created_at", "")[:10],
                "source": h.get("source", "unknown"),
                "language": h.get("language", "en"),
            } for h in history])

            fig = px.bar(df, x="title", y="words", color="source",
                         title="Content Word Count History",
                         color_discrete_map={"video": "#8b5cf6", "ai_writer": "#06b6d4", "voice": "#10b981"})
            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis_tickangle=-45,
                height=400,
            )
            st.plotly_chart(fig, use_container_width=True)

            # Language distribution
            if "language" in df.columns:
                lang_counts = df["language"].value_counts()
                fig2 = px.pie(values=lang_counts.values, names=lang_counts.index,
                              title="Content Language Distribution",
                              color_discrete_sequence=["#8b5cf6", "#06b6d4", "#10b981", "#f59e0b"])
                fig2.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    height=350,
                )
                st.plotly_chart(fig2, use_container_width=True)

        except ImportError:
            for h in history:
                st.markdown(f"- **{h.get('title', 'Untitled')}** — {h.get('word_count', 0)} words ({h.get('created_at', '')[:10]})")

        # Summary stats
        st.markdown("### 📈 Summary")
        total_words = sum(h.get("word_count", 0) for h in history)
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Content Pieces", len(history))
        m2.metric("Total Words Written", f"{total_words:,}")
        m3.metric("Avg Words per Post", f"{total_words // max(len(history), 1):,}")
    else:
        st.info("No content history yet. Generate some content first! 🚀")

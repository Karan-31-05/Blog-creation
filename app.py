"""
BlogForge AI — Premium AI-Powered Blog Generation Platform
Main application entry point with custom dark theme.
"""

import streamlit as st

# ── Page Config ──────────────────────────────────────────
st.set_page_config(
    page_title="BlogForge AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS Theme ─────────────────────────────────────
st.markdown("""
<style>
    /* ── Google Font Import ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Global Theme ── */
    :root {
        --bg-primary: #0a0e1a;
        --bg-secondary: #111827;
        --bg-card: rgba(17, 24, 39, 0.7);
        --border-color: rgba(99, 102, 241, 0.2);
        --text-primary: #f1f5f9;
        --text-secondary: #94a3b8;
        --accent-gradient: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
        --accent-purple: #8b5cf6;
        --accent-cyan: #06b6d4;
        --accent-green: #10b981;
        --glow-purple: rgba(139, 92, 246, 0.3);
    }

    /* ── Global Styles ── */
    .stApp {
        font-family: 'Inter', sans-serif !important;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%) !important;
        border-right: 1px solid var(--border-color) !important;
    }

    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: var(--text-primary) !important;
    }

    /* ── Cards / Glass Effect ── */
    .glass-card {
        background: rgba(17, 24, 39, 0.6);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 16px;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(139, 92, 246, 0.4);
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.15);
        transform: translateY(-2px);
    }

    /* ── Feature Cards ── */
    .feature-card {
        background: linear-gradient(145deg, rgba(17, 24, 39, 0.8), rgba(30, 27, 75, 0.4));
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 16px;
        padding: 28px;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        min-height: 200px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    .feature-card:hover {
        border-color: var(--accent-purple);
        box-shadow: 0 12px 40px rgba(139, 92, 246, 0.2);
        transform: translateY(-4px);
    }
    .feature-icon {
        font-size: 48px;
        margin-bottom: 12px;
        display: block;
    }
    .feature-title {
        font-size: 18px;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 8px;
    }
    .feature-desc {
        font-size: 13px;
        color: var(--text-secondary);
        line-height: 1.5;
    }

    /* ── Hero Section ── */
    .hero-title {
        font-size: 56px;
        font-weight: 800;
        background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin-bottom: 8px;
        line-height: 1.1;
    }
    .hero-subtitle {
        font-size: 20px;
        color: var(--text-secondary);
        text-align: center;
        margin-bottom: 40px;
        font-weight: 300;
    }

    /* ── Stats Row ── */
    .stat-card {
        background: linear-gradient(145deg, rgba(99, 102, 241, 0.1), rgba(6, 182, 212, 0.05));
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .stat-number {
        font-size: 36px;
        font-weight: 800;
        background: linear-gradient(135deg, #8b5cf6, #06b6d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .stat-label {
        font-size: 13px;
        color: var(--text-secondary);
        margin-top: 4px;
    }

    /* ── Badge ── */
    .badge {
        display: inline-block;
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: white;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    .badge-green {
        background: linear-gradient(135deg, #059669, #10b981);
    }
    .badge-cyan {
        background: linear-gradient(135deg, #0891b2, #06b6d4);
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.4) !important;
    }

    /* ── Inputs ── */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        border-radius: 10px !important;
        border-color: rgba(99, 102, 241, 0.3) !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        border-radius: 10px !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px !important;
        padding: 8px 20px !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* ── Metrics ── */
    [data-testid="stMetric"] {
        background: rgba(17, 24, 39, 0.5);
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 12px;
        padding: 16px;
    }

    /* ── Score Gauge ── */
    .score-gauge {
        width: 120px;
        height: 120px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 32px;
        font-weight: 800;
        margin: 0 auto;
        color: white;
    }
    .score-high { background: linear-gradient(135deg, #059669, #10b981); }
    .score-mid { background: linear-gradient(135deg, #d97706, #f59e0b); }
    .score-low { background: linear-gradient(135deg, #dc2626, #ef4444); }

    /* ── Animations ── */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .animate-in {
        animation: fadeIn 0.6s ease forwards;
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    .pulse {
        animation: pulse 2s ease-in-out infinite;
    }

    /* ── Divider ── */
    .gradient-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #6366f1, #06b6d4, transparent);
        margin: 32px 0;
        border: none;
    }

    /* ── Footer ── */
    .footer {
        text-align: center;
        color: var(--text-secondary);
        font-size: 13px;
        padding: 24px 0;
        border-top: 1px solid rgba(99, 102, 241, 0.1);
        margin-top: 48px;
    }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 16px 0;">
        <div style="font-size: 40px;">🚀</div>
        <div style="font-size: 24px; font-weight: 800;
             background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
             -webkit-background-clip: text; -webkit-text-fill-color: transparent;
             background-clip: text;">BlogForge AI</div>
        <div style="font-size: 12px; color: #94a3b8; margin-top: 4px;">
            AI-Powered Content Platform
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    ### 📌 Quick Navigation
    Use the sidebar pages to access:
    - 🎥 **Video to Blog** — Core feature
    - 🧠 **AI Writer** — Generate from topics
    - 🔍 **SEO Studio** — Optimize content
    - 📊 **Analytics** — Track scores
    - 🗣️ **Voice to Blog** — Speak & create
    - 🔄 **Content Tools** — Adapt & transform
    - 👤 **My Content** — History & drafts
    """)

    st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

    # API Key status
    import os
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "")
    if api_key:
        st.markdown('<span class="badge badge-green">✓ Gemini Connected</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="badge">⚡ BART Mode (Local)</span>', unsafe_allow_html=True)
        st.caption("Add GEMINI_API_KEY to `.env` for full features")


# ── Hero Section ─────────────────────────────────────────
st.markdown("""
<div class="animate-in">
    <div class="hero-title">BlogForge AI</div>
    <div class="hero-subtitle">
        Transform videos, voice, and ideas into stunning blog posts<br>
        with the power of AI — in English & Tamil 🇮🇳
    </div>
</div>
""", unsafe_allow_html=True)


# ── Stats Row ────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">25+</div>
        <div class="stat-label">AI Features</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">12</div>
        <div class="stat-label">Languages</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">8</div>
        <div class="stat-label">Tones & Styles</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">6</div>
        <div class="stat-label">Content Formats</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)


# ── Feature Grid ─────────────────────────────────────────
st.markdown("### ✨ Platform Features")
st.markdown("")

# Row 1
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown("""
    <div class="feature-card">
        <span class="feature-icon">🎥</span>
        <div class="feature-title">Video to Blog</div>
        <div class="feature-desc">Convert YouTube videos & local files into structured blog posts</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="feature-card">
        <span class="feature-icon">🧠</span>
        <div class="feature-title">AI Writer</div>
        <div class="feature-desc">Generate blogs from topics with AI-powered outlines & content</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="feature-card">
        <span class="feature-icon">🔍</span>
        <div class="feature-title">SEO Studio</div>
        <div class="feature-desc">Keyword analysis, SEO scoring, meta generation & optimization</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown("""
    <div class="feature-card">
        <span class="feature-icon">🌍</span>
        <div class="feature-title">Multilingual</div>
        <div class="feature-desc">Generate & translate content in English, Tamil & 10+ languages</div>
    </div>
    """, unsafe_allow_html=True)

# Row 2
c5, c6, c7, c8 = st.columns(4)

with c5:
    st.markdown("""
    <div class="feature-card">
        <span class="feature-icon">🎭</span>
        <div class="feature-title">Tone & Style</div>
        <div class="feature-desc">8 writing tones — formal, casual, Gen Z, LinkedIn & more</div>
    </div>
    """, unsafe_allow_html=True)

with c6:
    st.markdown("""
    <div class="feature-card">
        <span class="feature-icon">📊</span>
        <div class="feature-title">Analytics</div>
        <div class="feature-desc">Readability scores, engagement prediction & content metrics</div>
    </div>
    """, unsafe_allow_html=True)

with c7:
    st.markdown("""
    <div class="feature-card">
        <span class="feature-icon">🗣️</span>
        <div class="feature-title">Voice to Blog</div>
        <div class="feature-desc">Speak into your mic and let AI convert it into a blog post</div>
    </div>
    """, unsafe_allow_html=True)

with c8:
    st.markdown("""
    <div class="feature-card">
        <span class="feature-icon">🔄</span>
        <div class="feature-title">Content Tools</div>
        <div class="feature-desc">Summarize, paraphrase, adapt to Twitter, LinkedIn & more</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="gradient-divider"></div>', unsafe_allow_html=True)

# ── Getting Started ──────────────────────────────────────
st.markdown("### 🚀 Getting Started")

st.markdown("""
<div class="glass-card">
    <div style="display: flex; gap: 32px; flex-wrap: wrap;">
        <div style="flex: 1; min-width: 200px;">
            <h4>1️⃣ Set Up API Key (Optional)</h4>
            <p style="color: #94a3b8; font-size: 14px;">
                Add your free <a href="https://aistudio.google.com/apikey" target="_blank">Gemini API key</a>
                to <code>.env</code> for full AI features.<br>
                Without it, the app uses local BART model.
            </p>
        </div>
        <div style="flex: 1; min-width: 200px;">
            <h4>2️⃣ Choose Your Tool</h4>
            <p style="color: #94a3b8; font-size: 14px;">
                Navigate to any page in the sidebar.<br>
                Start with <b>🎥 Video to Blog</b> for the core feature.
            </p>
        </div>
        <div style="flex: 1; min-width: 200px;">
            <h4>3️⃣ Create & Export</h4>
            <p style="color: #94a3b8; font-size: 14px;">
                Generate content, customize tone & language,<br>
                then download, copy, or save as draft.
            </p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ── Footer ───────────────────────────────────────────────
st.markdown("""
<div class="footer">
    <div>🚀 BlogForge AI — Built with Streamlit, Whisper, BART & Gemini</div>
    <div style="margin-top: 4px;">Made with ❤️ for content creators everywhere</div>
</div>
""", unsafe_allow_html=True)

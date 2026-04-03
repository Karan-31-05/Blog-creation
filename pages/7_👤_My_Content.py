"""
👤 My Content — Content history, saved drafts, and version management.
"""

import streamlit as st
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.storage import (
    get_history, get_drafts, get_draft, update_draft,
    delete_history_entry, delete_draft, save_draft
)
from src.version_manager import list_versions, diff_versions, get_version_stats

st.set_page_config(page_title="My Content — BlogForge AI", page_icon="👤", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', sans-serif !important; }
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important; border: none !important;
        border-radius: 12px !important; font-weight: 600 !important;
    }
    .content-item {
        background: rgba(17, 24, 39, 0.5);
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        transition: all 0.3s ease;
    }
    .content-item:hover {
        border-color: #8b5cf6;
        box-shadow: 0 4px 15px rgba(139, 92, 246, 0.15);
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<h1 style="background: linear-gradient(135deg, #6366f1, #8b5cf6, #06b6d4);
   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
   background-clip: text; font-size: 36px; text-align: center;">
    👤 My Content
</h1>
<p style="color: #94a3b8; text-align: center;">Your content history, saved drafts, and version management</p>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📚 History", "📝 Drafts", "🔄 Versions"])

# ── Tab 1: Content History ───────────────────────────────
with tab1:
    st.markdown("### 📚 Content History")

    history = get_history(limit=50)

    if history:
        # Summary stats
        hm1, hm2, hm3 = st.columns(3)
        total_words = sum(h.get("word_count", 0) for h in history)
        hm1.metric("📄 Total Posts", len(history))
        hm2.metric("📝 Total Words", f"{total_words:,}")
        hm3.metric("📊 Avg Words/Post", f"{total_words // max(len(history), 1):,}")

        st.markdown("---")

        for entry in history:
            source_icons = {"video": "🎥", "ai_writer": "🧠", "voice": "🗣️"}
            source = entry.get("source", "unknown")
            icon = source_icons.get(source, "📄")
            lang = entry.get("language", "en").upper()

            st.markdown(f"""
            <div class="content-item">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong style="font-size: 16px;">{icon} {entry.get('title', 'Untitled')}</strong>
                        <span style="background: rgba(99,102,241,0.2); color: #a78bfa; padding: 2px 8px;
                              border-radius: 6px; font-size: 11px; margin-left: 8px;">{lang}</span>
                    </div>
                    <span style="color: #94a3b8; font-size: 12px;">
                        {entry.get('created_at', '')[:16].replace('T', ' ')} • {entry.get('word_count', 0)} words
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"View: {entry.get('title', 'Untitled')[:40]}...", expanded=False):
                st.markdown(entry.get("content", "No content"))

                ec1, ec2, ec3 = st.columns(3)
                with ec1:
                    st.download_button(
                        "📥 Download",
                        data=entry.get("content", ""),
                        file_name=f"{entry.get('id', 'blog')}.md",
                        mime="text/markdown",
                        key=f"hist_dl_{entry.get('id')}"
                    )
                with ec2:
                    if st.button("📋 Copy to Draft", key=f"hist_draft_{entry.get('id')}"):
                        draft_id = save_draft(
                            entry.get("title", "Untitled"),
                            entry.get("content", "")
                        )
                        st.success(f"Copied to drafts! (ID: {draft_id})")
                with ec3:
                    if st.button("🗑️ Delete", key=f"hist_del_{entry.get('id')}"):
                        delete_history_entry(entry.get("id"))
                        st.success("Deleted!")
                        st.rerun()
    else:
        st.info("No content history yet. Generate some content using the sidebar tools! 🚀")

# ── Tab 2: Saved Drafts ─────────────────────────────────
with tab2:
    st.markdown("### 📝 Saved Drafts")

    drafts = get_drafts()

    if drafts:
        st.caption(f"{len(drafts)} draft(s) saved")

        for draft in drafts:
            st.markdown(f"""
            <div class="content-item">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <strong>{draft.get('title', 'Untitled Draft')}</strong>
                    <span style="color: #94a3b8; font-size: 12px;">
                        Last edited: {draft.get('updated_at', '')[:16].replace('T', ' ')}
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"Edit: {draft.get('title', 'Untitled')[:40]}...", expanded=False):
                # Editable content
                edited_title = st.text_input(
                    "Title",
                    value=draft.get("title", ""),
                    key=f"draft_title_{draft.get('id')}"
                )
                edited_content = st.text_area(
                    "Content (Markdown)",
                    value=draft.get("content", ""),
                    height=300,
                    key=f"draft_content_{draft.get('id')}"
                )

                dc1, dc2, dc3, dc4 = st.columns(4)
                with dc1:
                    if st.button("💾 Save Changes", key=f"draft_save_{draft.get('id')}"):
                        update_draft(draft.get("id"), title=edited_title, content=edited_content)
                        st.success("Draft updated!")
                        st.rerun()
                with dc2:
                    st.download_button(
                        "📥 Download",
                        data=draft.get("content", ""),
                        file_name=f"draft_{draft.get('id')}.md",
                        mime="text/markdown",
                        key=f"draft_dl_{draft.get('id')}"
                    )
                with dc3:
                    if st.button("👀 Preview", key=f"draft_preview_{draft.get('id')}"):
                        st.markdown("---")
                        st.markdown(edited_content)
                with dc4:
                    if st.button("🗑️ Delete", key=f"draft_del_{draft.get('id')}"):
                        delete_draft(draft.get("id"))
                        st.success("Draft deleted!")
                        st.rerun()
    else:
        st.info("No saved drafts yet. Save a draft from any generation page! ✍️")

    st.markdown("---")
    st.markdown("### ➕ Create New Draft")
    new_title = st.text_input("Draft Title", placeholder="My new blog post", key="new_draft_title")
    new_content = st.text_area("Draft Content", placeholder="Start writing...", height=200, key="new_draft_content")
    if st.button("📝 Create Draft", type="primary", key="new_draft_btn"):
        if new_title and new_content:
            draft_id = save_draft(new_title, new_content)
            st.success(f"Draft created! (ID: {draft_id})")
            st.rerun()
        else:
            st.warning("Enter both title and content.")

# ── Tab 3: Version History ───────────────────────────────
with tab3:
    st.markdown("### 🔄 Content Version History")
    st.markdown("*Track changes and restore previous versions of your content.*")

    # List content IDs from history
    history = get_history(limit=30)
    if history:
        content_options = {h.get("id"): h.get("title", "Untitled") for h in history}
        selected_id = st.selectbox(
            "Select content piece:",
            options=list(content_options.keys()),
            format_func=lambda x: content_options[x],
            key="ver_select"
        )

        if selected_id:
            versions = list_versions(selected_id)
            stats = get_version_stats(selected_id)

            if versions:
                st.metric("Total Versions", stats.get("total_versions", 0))

                for v in reversed(versions):
                    ver_num = v.get("version", "?")
                    timestamp = v.get("timestamp", "")[:16].replace("T", " ")
                    label = v.get("label", "")

                    with st.expander(f"Version {ver_num} — {timestamp} {f'({label})' if label else ''}"):
                        st.markdown(v.get("content", "No content"))

                # Diff comparison
                if len(versions) >= 2:
                    st.markdown("### 🔍 Compare Versions")
                    dc1, dc2 = st.columns(2)
                    ver_nums = [v.get("version") for v in versions]
                    with dc1:
                        va = st.selectbox("Version A", ver_nums, index=0, key="diff_a")
                    with dc2:
                        vb = st.selectbox("Version B", ver_nums, index=len(ver_nums)-1, key="diff_b")

                    if st.button("🔍 Show Diff", key="diff_btn"):
                        diff = diff_versions(selected_id, va, vb)
                        st.code(diff, language="diff")
            else:
                st.info("No versions saved for this content. Versions are created when you edit and save.")
    else:
        st.info("No content available. Generate content first! 🚀")

# ── Export All ───────────────────────────────────────────
st.markdown("---")
st.markdown("### 📦 Export All Content")

if st.button("📦 Export Everything as ZIP", key="export_all"):
    import zipfile
    import io
    import json

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        # Export history
        history = get_history(limit=100)
        for entry in history:
            fname = f"history/{entry.get('id', 'unknown')}_{entry.get('title', 'untitled')[:30]}.md"
            fname = fname.replace("/", "_").replace("\\", "_").replace(" ", "_")
            fname = f"history/{fname}"
            zf.writestr(fname, entry.get("content", ""))

        # Export drafts
        drafts = get_drafts()
        for draft in drafts:
            fname = f"drafts/{draft.get('id', 'unknown')}_{draft.get('title', 'untitled')[:30]}.md"
            fname = fname.replace(" ", "_")
            zf.writestr(fname, draft.get("content", ""))

        # Export metadata
        zf.writestr("metadata.json", json.dumps({
            "total_history": len(history),
            "total_drafts": len(drafts),
            "export_date": __import__("datetime").datetime.now().isoformat(),
        }, indent=2))

    st.download_button(
        "📥 Download ZIP",
        data=buffer.getvalue(),
        file_name="blogforge_export.zip",
        mime="application/zip",
        key="export_dl"
    )
    st.success("Export ready!")

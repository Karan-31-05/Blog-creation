"""
Content Version Manager — Track edits, restore previous versions, diff comparison.
"""

from src.storage import save_version, get_versions, get_version
from typing import Optional
import difflib


def create_version(content_id: str, content: str, label: str = "Auto-save") -> int:
    """Save a new version. Returns version number."""
    return save_version(content_id, content, label)


def list_versions(content_id: str) -> list[dict]:
    """Get all versions for a content piece."""
    return get_versions(content_id)


def restore_version(content_id: str, version_num: int) -> Optional[str]:
    """Restore a specific version. Returns the content or None."""
    version = get_version(content_id, version_num)
    return version["content"] if version else None


def diff_versions(content_id: str, version_a: int, version_b: int) -> str:
    """
    Generate a unified diff between two versions.
    Returns diff as a string.
    """
    va = get_version(content_id, version_a)
    vb = get_version(content_id, version_b)

    if not va or not vb:
        return "One or both versions not found."

    lines_a = va["content"].splitlines(keepends=True)
    lines_b = vb["content"].splitlines(keepends=True)

    diff = difflib.unified_diff(
        lines_a, lines_b,
        fromfile=f"Version {version_a} ({va.get('timestamp', 'N/A')})",
        tofile=f"Version {version_b} ({vb.get('timestamp', 'N/A')})",
        lineterm=""
    )
    return "\n".join(diff)


def get_version_stats(content_id: str) -> dict:
    """Get stats about all versions of a content piece."""
    versions = get_versions(content_id)
    if not versions:
        return {"total_versions": 0}

    word_counts = [len(v.get("content", "").split()) for v in versions]
    return {
        "total_versions": len(versions),
        "latest_version": versions[-1].get("version", 0),
        "first_saved": versions[0].get("timestamp", "N/A"),
        "last_saved": versions[-1].get("timestamp", "N/A"),
        "word_count_history": word_counts,
        "labels": [v.get("label", "") for v in versions],
    }

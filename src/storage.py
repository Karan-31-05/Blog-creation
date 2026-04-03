"""
Persistent Storage — Manages content history, drafts, and settings using JSON files.
"""

import json
import os
import uuid
from datetime import datetime
from typing import Optional

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
DRAFTS_DIR = os.path.join(DATA_DIR, "drafts")
VERSIONS_DIR = os.path.join(DATA_DIR, "versions")


def _ensure_dirs():
    """Create data directories if they don't exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(DRAFTS_DIR, exist_ok=True)
    os.makedirs(VERSIONS_DIR, exist_ok=True)


def _load_json(path: str) -> list | dict:
    """Load JSON file, return empty list if not found."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _save_json(path: str, data):
    """Save data to JSON file."""
    _ensure_dirs()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)


# --- History ---

def save_to_history(title: str, content: str, source: str = "video",
                    language: str = "en", metadata: dict = None) -> str:
    """Save generated content to history. Returns the entry ID."""
    _ensure_dirs()
    history = _load_json(HISTORY_FILE)
    entry_id = str(uuid.uuid4())[:8]
    entry = {
        "id": entry_id,
        "title": title,
        "content": content,
        "source": source,
        "language": language,
        "metadata": metadata or {},
        "created_at": datetime.now().isoformat(),
        "word_count": len(content.split()),
    }
    history.insert(0, entry)  # newest first
    # Keep last 100 entries
    history = history[:100]
    _save_json(HISTORY_FILE, history)
    return entry_id


def get_history(limit: int = 50) -> list[dict]:
    """Get content history, newest first."""
    history = _load_json(HISTORY_FILE)
    return history[:limit]


def get_history_entry(entry_id: str) -> Optional[dict]:
    """Get a specific history entry by ID."""
    history = _load_json(HISTORY_FILE)
    for entry in history:
        if entry.get("id") == entry_id:
            return entry
    return None


def delete_history_entry(entry_id: str) -> bool:
    """Delete a history entry."""
    history = _load_json(HISTORY_FILE)
    filtered = [e for e in history if e.get("id") != entry_id]
    if len(filtered) < len(history):
        _save_json(HISTORY_FILE, filtered)
        return True
    return False


# --- Drafts ---

def save_draft(title: str, content: str, metadata: dict = None) -> str:
    """Save a draft. Returns draft ID."""
    _ensure_dirs()
    draft_id = str(uuid.uuid4())[:8]
    draft = {
        "id": draft_id,
        "title": title,
        "content": content,
        "metadata": metadata or {},
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
    draft_path = os.path.join(DRAFTS_DIR, f"{draft_id}.json")
    _save_json(draft_path, draft)
    return draft_id


def get_drafts() -> list[dict]:
    """List all saved drafts."""
    _ensure_dirs()
    drafts = []
    for fname in os.listdir(DRAFTS_DIR):
        if fname.endswith(".json"):
            draft = _load_json(os.path.join(DRAFTS_DIR, fname))
            if draft:
                drafts.append(draft)
    drafts.sort(key=lambda d: d.get("updated_at", ""), reverse=True)
    return drafts


def get_draft(draft_id: str) -> Optional[dict]:
    """Load a specific draft."""
    path = os.path.join(DRAFTS_DIR, f"{draft_id}.json")
    data = _load_json(path)
    return data if data else None


def update_draft(draft_id: str, title: str = None, content: str = None) -> bool:
    """Update an existing draft."""
    path = os.path.join(DRAFTS_DIR, f"{draft_id}.json")
    draft = _load_json(path)
    if not draft:
        return False
    if title:
        draft["title"] = title
    if content:
        draft["content"] = content
    draft["updated_at"] = datetime.now().isoformat()
    _save_json(path, draft)
    return True


def delete_draft(draft_id: str) -> bool:
    """Delete a draft."""
    path = os.path.join(DRAFTS_DIR, f"{draft_id}.json")
    if os.path.exists(path):
        os.remove(path)
        return True
    return False


# --- Content Versions ---

def save_version(content_id: str, content: str, label: str = "") -> int:
    """Save a new version of content. Returns version number."""
    _ensure_dirs()
    versions_file = os.path.join(VERSIONS_DIR, f"{content_id}.json")
    versions = _load_json(versions_file)
    if not isinstance(versions, list):
        versions = []

    version_num = len(versions) + 1
    versions.append({
        "version": version_num,
        "content": content,
        "label": label,
        "timestamp": datetime.now().isoformat(),
    })
    # Keep last 10 versions
    versions = versions[-10:]
    _save_json(versions_file, versions)
    return version_num


def get_versions(content_id: str) -> list[dict]:
    """Get all versions of a content piece."""
    versions_file = os.path.join(VERSIONS_DIR, f"{content_id}.json")
    versions = _load_json(versions_file)
    return versions if isinstance(versions, list) else []


def get_version(content_id: str, version_num: int) -> Optional[dict]:
    """Get a specific version."""
    versions = get_versions(content_id)
    for v in versions:
        if v.get("version") == version_num:
            return v
    return None

"""
Analytics Engine — Readability scoring, engagement prediction, content statistics.
"""

import re
from datetime import datetime


def analyze_content(text: str, title: str = "") -> dict:
    """
    Comprehensive content analysis.
    Returns readability, engagement prediction, and content stats.
    """
    from src.seo_engine import calculate_readability

    readability = calculate_readability(text)
    words = text.split()
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    headings = re.findall(r'^#{1,6}\s+(.+)$', text, re.MULTILINE)

    # Content stats
    stats = {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "paragraph_count": len(paragraphs),
        "heading_count": len(headings),
        "reading_time_min": max(1, round(len(words) / 200)),
        "speaking_time_min": max(1, round(len(words) / 130)),
        "character_count": len(text),
        "avg_word_length": round(sum(len(w) for w in words) / max(len(words), 1), 1),
    }

    # Engagement prediction (0-100)
    engagement = _predict_engagement(text, title, readability, stats)

    return {
        "readability": readability,
        "stats": stats,
        "engagement": engagement,
        "timestamp": datetime.now().isoformat(),
    }


def _predict_engagement(text: str, title: str, readability: dict, stats: dict) -> dict:
    """
    Predict engagement potential based on content features.
    Returns scores for different engagement factors.
    """
    scores = {}

    # 1. Title strength (0-25)
    title_score = 0
    if title:
        title_words = len(title.split())
        if 5 <= title_words <= 12:
            title_score += 10
        elif title_words > 0:
            title_score += 5

        # Power words
        power_words = {"how", "why", "best", "top", "ultimate", "guide", "secret",
                       "proven", "essential", "complete", "amazing", "surprising"}
        if any(w.lower() in power_words for w in title.split()):
            title_score += 8

        # Contains number
        if re.search(r'\d', title):
            title_score += 7
    scores["title_strength"] = min(title_score, 25)

    # 2. Content depth (0-25)
    depth_score = 0
    wc = stats["word_count"]
    if wc >= 1200:
        depth_score += 10
    elif wc >= 600:
        depth_score += 7
    elif wc >= 300:
        depth_score += 4

    if stats["heading_count"] >= 4:
        depth_score += 8
    elif stats["heading_count"] >= 2:
        depth_score += 4

    # Has lists
    if re.search(r'^[-*]\s', text, re.MULTILINE):
        depth_score += 4

    # Has emphasis
    if re.search(r'\*\*[^*]+\*\*', text):
        depth_score += 3

    scores["content_depth"] = min(depth_score, 25)

    # 3. Readability (0-25)
    flesch = readability.get("flesch_ease", 50)
    if 50 <= flesch <= 70:
        read_score = 25  # Sweet spot
    elif 40 <= flesch < 50 or 70 < flesch <= 80:
        read_score = 18
    elif 30 <= flesch < 40 or 80 < flesch <= 90:
        read_score = 12
    else:
        read_score = 6
    scores["readability"] = read_score

    # 4. Formatting & Structure (0-25)
    format_score = 0
    if stats["paragraph_count"] >= 4:
        format_score += 7
    if re.search(r'!\[', text):
        format_score += 6  # Has images
    if re.search(r'\[.+\]\(.+\)', text):
        format_score += 4  # Has links
    if re.search(r'```', text):
        format_score += 4  # Has code blocks
    if re.search(r'^>\s', text, re.MULTILINE):
        format_score += 4  # Has blockquotes
    scores["formatting"] = min(format_score, 25)

    total = sum(scores.values())
    rating = (
        "🔥 Viral Potential" if total >= 80 else
        "🟢 High Engagement" if total >= 60 else
        "🟡 Moderate Engagement" if total >= 40 else
        "🟠 Needs Improvement" if total >= 20 else
        "🔴 Low Engagement"
    )

    return {
        "total_score": total,
        "scores": scores,
        "rating": rating,
    }


def compare_versions(text_a: str, text_b: str) -> dict:
    """Compare two versions of content for analytics."""
    analysis_a = analyze_content(text_a)
    analysis_b = analyze_content(text_b)

    return {
        "version_a": analysis_a,
        "version_b": analysis_b,
        "word_count_diff": analysis_b["stats"]["word_count"] - analysis_a["stats"]["word_count"],
        "readability_diff": (
            analysis_b["readability"]["flesch_ease"] - analysis_a["readability"]["flesch_ease"]
        ),
        "engagement_diff": (
            analysis_b["engagement"]["total_score"] - analysis_a["engagement"]["total_score"]
        ),
    }

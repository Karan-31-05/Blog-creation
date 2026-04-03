"""
SEO Optimization Engine — Keyword analysis, SEO scoring, meta generation, heading optimization.
"""

import re
import math
from collections import Counter
from typing import Optional


def extract_keywords(text: str, top_n: int = 10) -> list[dict]:
    """
    Extract top keywords using TF-IDF-like frequency analysis.
    Returns list of {"keyword": str, "count": int, "density": float}
    """
    # Simple stopwords list
    stopwords = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "shall", "can", "need", "dare", "ought",
        "used", "to", "of", "in", "for", "on", "with", "at", "by", "from",
        "as", "into", "through", "during", "before", "after", "above", "below",
        "between", "out", "off", "over", "under", "again", "further", "then",
        "once", "here", "there", "when", "where", "why", "how", "all", "each",
        "every", "both", "few", "more", "most", "other", "some", "such", "no",
        "nor", "not", "only", "own", "same", "so", "than", "too", "very",
        "just", "because", "but", "and", "or", "if", "while", "that", "this",
        "these", "those", "it", "its", "i", "me", "my", "we", "our", "you",
        "your", "he", "him", "his", "she", "her", "they", "them", "their",
        "what", "which", "who", "whom", "about", "also", "up", "one", "two",
    }

    # Clean and tokenize
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    filtered = [w for w in words if w not in stopwords]
    total_words = len(filtered) if filtered else 1

    # Count frequencies
    counter = Counter(filtered)

    # Also extract 2-word phrases (bigrams)
    bigrams = []
    for i in range(len(filtered) - 1):
        bigram = f"{filtered[i]} {filtered[i+1]}"
        bigrams.append(bigram)
    bigram_counter = Counter(bigrams)

    # Combine single words and bigrams
    results = []
    for word, count in counter.most_common(top_n):
        results.append({
            "keyword": word,
            "count": count,
            "density": round((count / total_words) * 100, 2),
        })

    for bigram, count in bigram_counter.most_common(5):
        if count >= 2:
            results.append({
                "keyword": bigram,
                "count": count,
                "density": round((count / total_words) * 100, 2),
            })

    results.sort(key=lambda x: x["count"], reverse=True)
    return results[:top_n]


def calculate_readability(text: str) -> dict:
    """
    Calculate readability metrics.
    Returns Flesch Reading Ease, Flesch-Kincaid Grade, and Gunning Fog Index.
    """
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    words = re.findall(r'\b\w+\b', text)
    syllable_count = sum(_count_syllables(w) for w in words)

    num_sentences = max(len(sentences), 1)
    num_words = max(len(words), 1)
    num_syllables = max(syllable_count, 1)

    # Complex words (3+ syllables)
    complex_words = sum(1 for w in words if _count_syllables(w) >= 3)

    # Flesch Reading Ease (0-100, higher = easier)
    flesch_ease = 206.835 - 1.015 * (num_words / num_sentences) - 84.6 * (num_syllables / num_words)
    flesch_ease = max(0, min(100, flesch_ease))

    # Flesch-Kincaid Grade Level
    fk_grade = 0.39 * (num_words / num_sentences) + 11.8 * (num_syllables / num_words) - 15.59
    fk_grade = max(0, fk_grade)

    # Gunning Fog Index
    fog = 0.4 * ((num_words / num_sentences) + 100 * (complex_words / num_words))

    return {
        "flesch_ease": round(flesch_ease, 1),
        "flesch_grade": round(fk_grade, 1),
        "gunning_fog": round(fog, 1),
        "avg_sentence_length": round(num_words / num_sentences, 1),
        "complex_word_pct": round((complex_words / num_words) * 100, 1),
        "reading_level": _reading_level(flesch_ease),
    }


def _count_syllables(word: str) -> int:
    """Estimate syllable count for an English word."""
    word = word.lower().strip()
    if len(word) <= 3:
        return 1
    vowels = "aeiou"
    count = 0
    prev_vowel = False
    for char in word:
        is_vowel = char in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel
    if word.endswith("e") and count > 1:
        count -= 1
    return max(count, 1)


def _reading_level(flesch_score: float) -> str:
    """Convert Flesch score to reading level label."""
    if flesch_score >= 80:
        return "Easy (6th grade)"
    elif flesch_score >= 60:
        return "Standard (8th-9th grade)"
    elif flesch_score >= 40:
        return "Intermediate (10th-12th grade)"
    elif flesch_score >= 20:
        return "Difficult (College)"
    else:
        return "Very Difficult (Graduate)"


def calculate_seo_score(text: str, title: str = "", meta_desc: str = "",
                        target_keywords: list[str] = None) -> dict:
    """
    Calculate comprehensive SEO score (0-100).
    Checks: word count, keyword usage, headings, meta, readability.
    """
    scores = {}
    details = []

    # 1. Word Count (max 20 pts)
    word_count = len(text.split())
    if word_count >= 1500:
        scores["word_count"] = 20
        details.append("✅ Excellent word count (1500+)")
    elif word_count >= 800:
        scores["word_count"] = 15
        details.append("✅ Good word count (800+)")
    elif word_count >= 300:
        scores["word_count"] = 10
        details.append("⚠️ Moderate word count — aim for 800+ words")
    else:
        scores["word_count"] = 5
        details.append("❌ Too short — aim for at least 300 words")

    # 2. Heading Structure (max 15 pts)
    h1_count = len(re.findall(r'^# [^#]', text, re.MULTILINE))
    h2_count = len(re.findall(r'^## [^#]', text, re.MULTILINE))
    h3_count = len(re.findall(r'^### [^#]', text, re.MULTILINE))

    heading_score = 0
    if h1_count == 1:
        heading_score += 5
        details.append("✅ Single H1 heading")
    elif h1_count > 1:
        heading_score += 2
        details.append("⚠️ Multiple H1s — use only one")
    else:
        details.append("❌ Missing H1 heading")

    if h2_count >= 2:
        heading_score += 5
        details.append(f"✅ Good H2 structure ({h2_count} sections)")
    elif h2_count >= 1:
        heading_score += 3
        details.append("⚠️ Need more H2 sections")
    else:
        details.append("❌ No H2 headings")

    if h3_count >= 1:
        heading_score += 5
        details.append(f"✅ Has H3 sub-sections ({h3_count})")
    else:
        heading_score += 2
        details.append("💡 Consider adding H3 sub-sections")

    scores["headings"] = heading_score

    # 3. Meta Information (max 15 pts)
    meta_score = 0
    if title and 10 <= len(title) <= 70:
        meta_score += 8
        details.append("✅ Good title length")
    elif title:
        meta_score += 4
        details.append("⚠️ Title should be 10-70 characters")
    else:
        details.append("❌ Missing title")

    if meta_desc and 50 <= len(meta_desc) <= 160:
        meta_score += 7
        details.append("✅ Good meta description length")
    elif meta_desc:
        meta_score += 3
        details.append("⚠️ Meta description should be 50-160 characters")
    else:
        details.append("❌ Missing meta description")

    scores["meta"] = meta_score

    # 4. Keyword Usage (max 25 pts)
    keyword_score = 0
    if target_keywords:
        text_lower = text.lower()
        for kw in target_keywords[:5]:
            kw_lower = kw.lower()
            count = text_lower.count(kw_lower)
            density = (count / max(word_count, 1)) * 100
            if 0.5 <= density <= 3.0:
                keyword_score += 5
                details.append(f"✅ Keyword '{kw}' — good density ({density:.1f}%)")
            elif count > 0:
                keyword_score += 2
                details.append(f"⚠️ Keyword '{kw}' — density {density:.1f}% (aim for 0.5-3%)")
            else:
                details.append(f"❌ Keyword '{kw}' — not found in content")
    else:
        keyword_score = 12
        details.append("💡 Add target keywords for better optimization")

    scores["keywords"] = min(keyword_score, 25)

    # 5. Readability (max 15 pts)
    readability = calculate_readability(text)
    flesch = readability["flesch_ease"]
    if 50 <= flesch <= 80:
        scores["readability"] = 15
        details.append(f"✅ Good readability (Flesch: {flesch})")
    elif 30 <= flesch < 50 or 80 < flesch:
        scores["readability"] = 10
        details.append(f"⚠️ Readability could be better (Flesch: {flesch})")
    else:
        scores["readability"] = 5
        details.append(f"❌ Poor readability (Flesch: {flesch})")

    # 6. Content Features (max 10 pts)
    feature_score = 0
    if re.search(r'[-*] ', text):
        feature_score += 3
        details.append("✅ Uses bullet points/lists")
    if re.search(r'\*\*[^*]+\*\*', text):
        feature_score += 2
        details.append("✅ Uses bold text for emphasis")
    if re.search(r'\[.+\]\(.+\)', text):
        feature_score += 3
        details.append("✅ Contains links")
    if re.search(r'!\[', text):
        feature_score += 2
        details.append("✅ Contains images")

    if feature_score == 0:
        details.append("💡 Add lists, bold text, links, or images")

    scores["features"] = min(feature_score, 10)

    total = sum(scores.values())

    return {
        "total_score": min(total, 100),
        "scores": scores,
        "details": details,
        "readability": readability,
        "word_count": word_count,
        "reading_time_min": max(1, round(word_count / 200)),
    }


def generate_meta_title(content: str) -> str:
    """Generate an SEO-optimized meta title from content."""
    try:
        from src.llm_client import generate_text
        prompt = (
            "Generate a single SEO-optimized meta title (50-60 characters) for this blog content. "
            "Make it compelling and include the main topic. "
            "Output ONLY the title, nothing else.\n\n"
            f"{content[:2000]}"
        )
        result = generate_text(prompt)
        return result.strip('"\'') if result else ""
    except Exception:
        # Fallback: extract first heading
        match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        return match.group(1)[:60] if match else "Blog Post"


def generate_meta_description(content: str) -> str:
    """Generate an SEO meta description from content."""
    try:
        from src.llm_client import generate_text
        prompt = (
            "Generate a single SEO meta description (120-155 characters) for this blog content. "
            "Make it compelling with a call to action. "
            "Output ONLY the description, nothing else.\n\n"
            f"{content[:2000]}"
        )
        result = generate_text(prompt)
        return result.strip('"\'') if result else ""
    except Exception:
        # Fallback: first 155 chars of content
        clean = re.sub(r'[#*\[\]()]', '', content)
        return clean[:155].strip()


def suggest_keywords(topic: str, count: int = 10) -> list[str]:
    """Suggest SEO keywords for a topic using LLM."""
    try:
        from src.llm_client import generate_json
        prompt = (
            f"Suggest {count} SEO keywords and long-tail keyword phrases for a blog about: {topic}\n"
            "Return as a JSON array of strings."
        )
        result = generate_json(prompt)
        if isinstance(result, list):
            return result[:count]
    except Exception:
        pass
    return []


def generate_headings(content: str, style: str = "professional") -> list[str]:
    """Generate optimized headings for content."""
    try:
        from src.llm_client import generate_json
        prompt = (
            f"Generate 5-8 {style} section headings (H2 level) for a blog with this content. "
            "Make them SEO-friendly and engaging. "
            "Return as a JSON array of strings.\n\n"
            f"{content[:2000]}"
        )
        result = generate_json(prompt)
        if isinstance(result, list):
            return result
    except Exception:
        pass
    return []

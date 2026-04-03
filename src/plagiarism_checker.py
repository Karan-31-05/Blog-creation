"""
Plagiarism Checker & Paraphraser — Ensures content uniqueness and provides rewriting.
"""

import re
import hashlib
from collections import Counter


def check_uniqueness(text: str) -> dict:
    """
    Analyze content uniqueness using sentence-level self-similarity.
    Returns uniqueness score and repeated phrases.
    """
    sentences = re.split(r'(?<=[.!?])\s+', text)
    sentences = [s.strip() for s in sentences if len(s.strip().split()) >= 4]

    if len(sentences) < 2:
        return {"uniqueness_score": 100, "repeated_phrases": [], "total_sentences": len(sentences)}

    # Check for repeated sentences (exact or near-exact)
    normalized = [re.sub(r'[^a-z0-9\s]', '', s.lower()).strip() for s in sentences]
    seen = {}
    duplicates = []
    for i, norm in enumerate(normalized):
        if norm in seen:
            duplicates.append(sentences[i][:80])
        else:
            seen[norm] = i

    # Check for repeated 3-word phrases
    words = re.findall(r'\b\w+\b', text.lower())
    trigrams = [" ".join(words[i:i + 3]) for i in range(len(words) - 2)]
    trigram_counts = Counter(trigrams)
    repeated_phrases = [phrase for phrase, count in trigram_counts.items() if count > 3]

    # Calculate uniqueness score
    dup_ratio = len(duplicates) / max(len(sentences), 1)
    phrase_penalty = min(len(repeated_phrases) * 2, 20)
    uniqueness = max(0, min(100, 100 - (dup_ratio * 60) - phrase_penalty))

    return {
        "uniqueness_score": round(uniqueness, 1),
        "duplicate_sentences": duplicates[:10],
        "repeated_phrases": repeated_phrases[:10],
        "total_sentences": len(sentences),
        "unique_sentences": len(sentences) - len(duplicates),
        "rating": _uniqueness_rating(uniqueness),
    }


def _uniqueness_rating(score: float) -> str:
    if score >= 90:
        return "🟢 Excellent"
    elif score >= 70:
        return "🟡 Good"
    elif score >= 50:
        return "🟠 Needs Improvement"
    else:
        return "🔴 Poor"


def paraphrase(text: str, style: str = "standard") -> str:
    """
    Paraphrase/rewrite text for uniqueness.
    style: 'standard', 'creative', 'simplified', 'expanded'
    """
    style_prompts = {
        "standard": "Paraphrase this text to express the same ideas with different wording. Maintain the same meaning and level of detail.",
        "creative": "Creatively rewrite this text using vivid language, metaphors, and unique expressions while preserving the core meaning.",
        "simplified": "Rewrite this text in simpler language. Use shorter sentences and easier vocabulary while keeping the meaning.",
        "expanded": "Expand and elaborate on this text. Add more detail, examples, and explanations while preserving the core message.",
    }

    try:
        from src.llm_client import generate_text
        system = style_prompts.get(style, style_prompts["standard"])
        prompt = f"Text to rewrite:\n\n{text}"
        result = generate_text(prompt, system)
        return result if result else text
    except Exception:
        return text


def rewrite_sentence(sentence: str) -> str:
    """Rewrite a single sentence for uniqueness."""
    try:
        from src.llm_client import generate_text
        prompt = f"Rewrite this sentence with different wording but same meaning. Output ONLY the rewritten sentence:\n\n{sentence}"
        result = generate_text(prompt)
        return result if result else sentence
    except Exception:
        return sentence

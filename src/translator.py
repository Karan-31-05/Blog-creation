"""
Translation Engine — Handles EN↔Tamil (and other languages) translation.
Uses googletrans as primary, falls back to Gemini LLM.
"""

from typing import Optional

# Language code mappings
SUPPORTED_LANGUAGES = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "ja": "Japanese",
    "ko": "Korean",
    "zh": "Chinese",
    "ar": "Arabic",
    "pt": "Portuguese",
    "ru": "Russian",
}


def detect_language(text: str) -> str:
    """Detect the language of the given text. Returns language code."""
    try:
        from googletrans import Translator
        translator = Translator()
        result = translator.detect(text)
        return result.lang if result and result.lang else "en"
    except Exception:
        # Fallback: basic heuristic for Tamil
        tamil_range = range(0x0B80, 0x0BFF + 1)
        tamil_chars = sum(1 for c in text if ord(c) in tamil_range)
        if tamil_chars > len(text) * 0.1:
            return "ta"
        return "en"


def translate(text: str, source_lang: str = "en", target_lang: str = "ta") -> str:
    """
    Translate text between languages.

    Primary: googletrans library
    Fallback: Gemini LLM translation
    """
    if source_lang == target_lang:
        return text

    # Try googletrans first
    try:
        from googletrans import Translator
        translator = Translator()
        result = translator.translate(text, src=source_lang, dest=target_lang)
        if result and result.text:
            return result.text
    except Exception as e:
        print(f"[Translator] googletrans failed: {e}, trying LLM fallback...")

    # Fallback to Gemini
    try:
        from src.llm_client import translate_text
        return translate_text(text, source_lang, target_lang)
    except Exception as e:
        print(f"[Translator] LLM fallback also failed: {e}")
        return text


def translate_blog_sections(sections: dict[str, str], source_lang: str = "en",
                            target_lang: str = "ta") -> dict[str, str]:
    """Translate a dict of blog sections (key=heading, value=content)."""
    translated = {}
    for heading, content in sections.items():
        translated_heading = translate(heading, source_lang, target_lang)
        translated_content = translate(content, source_lang, target_lang)
        translated[translated_heading] = translated_content
    return translated


def get_language_name(code: str) -> str:
    """Get human-readable language name from code."""
    return SUPPORTED_LANGUAGES.get(code, code)


def get_supported_languages() -> dict[str, str]:
    """Return dict of supported language codes → names."""
    return SUPPORTED_LANGUAGES.copy()

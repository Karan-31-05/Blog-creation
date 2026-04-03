"""
Text-to-Speech Engine — Convert blog text to audio (podcast-style).
Supports English and Tamil using gTTS.
"""

import os
import tempfile


def text_to_speech(text: str, language: str = "en", slow: bool = False) -> str:
    """
    Convert text to speech and save as MP3.
    Returns the path to the generated audio file.
    """
    try:
        from gtts import gTTS

        # Clean markdown formatting for speech
        clean_text = _clean_for_speech(text)

        tts = gTTS(text=clean_text, lang=language, slow=slow)

        fd, output_path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        tts.save(output_path)
        return output_path
    except Exception as e:
        raise RuntimeError(f"Text-to-Speech failed: {e}")


def _clean_for_speech(text: str) -> str:
    """Clean markdown formatting for natural speech."""
    import re

    # Remove markdown headings markers
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
    # Remove bold/italic markers
    text = re.sub(r'\*{1,3}([^*]+)\*{1,3}', r'\1', text)
    # Remove links, keep text
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    # Remove images
    text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'\1', text)
    # Remove code blocks
    text = re.sub(r'```[^`]*```', '', text, flags=re.DOTALL)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    # Remove horizontal rules
    text = re.sub(r'^---+$', '', text, flags=re.MULTILINE)
    # Remove list markers
    text = re.sub(r'^[-*+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)
    # Remove emojis (basic range)
    text = re.sub(r'[^\x00-\x7F\u0B80-\u0BFF]+', ' ', text)
    # Clean extra whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'  +', ' ', text)

    return text.strip()


def get_supported_tts_languages() -> dict:
    """Return languages supported by gTTS."""
    return {
        "en": "English",
        "ta": "Tamil",
        "hi": "Hindi",
        "es": "Spanish",
        "fr": "French",
        "de": "German",
        "ja": "Japanese",
        "ko": "Korean",
        "zh-CN": "Chinese (Simplified)",
        "ar": "Arabic",
        "pt": "Portuguese",
        "ru": "Russian",
    }

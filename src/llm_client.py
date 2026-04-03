"""
Unified LLM Client — Routes all AI text generation through Google Gemini API.
Falls back to local BART summarization if API is unavailable.
"""

import os
import json
from dotenv import load_dotenv

load_dotenv()

# Lazy-load the Gemini client
_gemini_model = None
_gemini_available = None


def _get_gemini():
    """Lazy-initialize the Gemini client."""
    global _gemini_model, _gemini_available
    if _gemini_available is not None:
        return _gemini_model if _gemini_available else None

    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        _gemini_available = False
        print("[LLM] No GEMINI_API_KEY found. Advanced features will use fallback mode.")
        return None

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        _gemini_model = genai.GenerativeModel("gemini-2.0-flash")
        _gemini_available = True
        print("[LLM] Gemini API connected successfully.")
        return _gemini_model
    except Exception as e:
        print(f"[LLM] Gemini init failed: {e}")
        _gemini_available = False
        return None


def is_llm_available() -> bool:
    """Check if the LLM backend is available."""
    _get_gemini()
    return _gemini_available


def generate_text(prompt: str, system_prompt: str = "", max_tokens: int = 4096) -> str:
    """
    Generate text using Gemini API.
    Returns empty string if unavailable.
    """
    model = _get_gemini()
    if model is None:
        return ""

    try:
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        response = model.generate_content(
            full_prompt,
            generation_config={
                "max_output_tokens": max_tokens,
                "temperature": 0.7,
            }
        )
        return response.text.strip()
    except Exception as e:
        print(f"[LLM] Generation error: {e}")
        return ""


def generate_json(prompt: str, system_prompt: str = "") -> dict | list | None:
    """Generate structured JSON from LLM. Returns parsed object or None."""
    system = (system_prompt or "") + "\n\nIMPORTANT: Respond ONLY with valid JSON. No markdown, no explanation."
    raw = generate_text(prompt, system)
    if not raw:
        return None
    # Strip markdown code fences if present
    raw = raw.strip()
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:])
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        print(f"[LLM] JSON parse failed: {raw[:200]}")
        return None


def translate_text(text: str, source_lang: str = "en", target_lang: str = "ta") -> str:
    """Translate text using Gemini."""
    lang_names = {"en": "English", "ta": "Tamil", "hi": "Hindi", "es": "Spanish", "fr": "French", "de": "German"}
    src = lang_names.get(source_lang, source_lang)
    tgt = lang_names.get(target_lang, target_lang)

    prompt = f"Translate the following text from {src} to {tgt}. Preserve all markdown formatting (headings, bold, lists, etc). Output ONLY the translated text.\n\n{text}"
    result = generate_text(prompt)
    return result if result else text


def adjust_tone(text: str, tone: str) -> str:
    """Rewrite text in the specified tone/style."""
    prompt = (
        f"Rewrite the following text in a {tone} tone/style. "
        f"Keep the same information and structure but change the writing style.\n\n{text}"
    )
    result = generate_text(prompt)
    return result if result else text


def improve_text(text: str, instruction: str) -> str:
    """Improve text based on a specific instruction."""
    prompt = f"Instruction: {instruction}\n\nText to improve:\n{text}\n\nProvide the improved version only."
    result = generate_text(prompt)
    return result if result else text


def chat(messages: list[dict], system_prompt: str = "") -> str:
    """
    Chat-style interaction. messages = [{"role": "user"/"assistant", "content": "..."}]
    """
    model = _get_gemini()
    if model is None:
        return "⚠️ AI assistant is not available. Please set GEMINI_API_KEY in your .env file."

    try:
        # Build conversation as a single prompt for simplicity
        conv = system_prompt + "\n\n" if system_prompt else ""
        for msg in messages:
            role = "User" if msg["role"] == "user" else "Assistant"
            conv += f"{role}: {msg['content']}\n\n"
        conv += "Assistant:"

        response = model.generate_content(
            conv,
            generation_config={"max_output_tokens": 2048, "temperature": 0.7}
        )
        return response.text.strip()
    except Exception as e:
        return f"⚠️ Error: {e}"

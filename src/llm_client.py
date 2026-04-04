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

# Lazy-load the Groq client
_groq_client = None
_groq_available = None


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


def _get_groq():
    """Lazy-initialize the Groq client."""
    global _groq_client, _groq_available
    if _groq_available is not None:
        return _groq_client if _groq_available else None

    api_key = os.getenv("GROQ_API_KEY", "")
    if not api_key:
        _groq_available = False
        return None

    try:
        from groq import Groq
        _groq_client = Groq(api_key=api_key)
        _groq_available = True
        print("[LLM] Groq API connected successfully.")
        return _groq_client
    except Exception as e:
        print(f"[LLM] Groq init failed: {e}")
        _groq_available = False
        return None


def is_llm_available() -> bool:
    """Check if any LLM backend is available."""
    _get_gemini()
    if _gemini_available:
        return True
    _get_groq()
    return _groq_available or False


def _generate_with_groq(prompt: str, system_prompt: str = "", max_tokens: int = 4096) -> str:
    """Generate text using Groq (Llama 3) as fallback."""
    client = _get_groq()
    if client is None:
        return ""

    try:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.7,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[LLM] Groq generation error: {e}")
        return ""


def generate_text(prompt: str, system_prompt: str = "", max_tokens: int = 4096) -> str:
    """
    Generate text using Gemini API, with Groq as fallback.
    Returns empty string if both are unavailable.
    """
    # Try Gemini first
    model = _get_gemini()
    if model is not None:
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
            print(f"[LLM] Gemini error: {e}, trying Groq fallback...")

    # Fallback to Groq
    return _generate_with_groq(prompt, system_prompt, max_tokens)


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

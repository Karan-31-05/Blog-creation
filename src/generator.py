"""
Enhanced Blog Generator — Gemini-first, with BART as fallback.
"""

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch
import re
import os
from datetime import datetime
from dotenv import load_dotenv

# Load .env from project root (not cwd)
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(_env_path)

MODEL_NAME = "sshleifer/distilbart-cnn-12-6"


def _chunk_text(text: str, max_words: int = 450) -> list[str]:
    """Split text into chunks of roughly max_words words."""
    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks, current_chunk, current_len = [], [], 0
    for sentence in sentences:
        words = len(sentence.split())
        if current_len + words > max_words and current_chunk:
            chunks.append(" ".join(current_chunk))
            current_chunk, current_len = [sentence], words
        else:
            current_chunk.append(sentence)
            current_len += words
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks


def generate_blog(transcript: str, language: str = "en", tone: str = "casual",
                  content_format: str = "blog", audience: str = "intermediate",
                  keywords: list[str] = None, use_llm: bool = True) -> str:
    """
    Generate a blog post from transcript.
    Strategy: Try Gemini FIRST, then Groq (free Llama 3), then BART as last resort.
    """
    if not transcript or len(transcript) < 50:
        return "The video was too short or silent to generate a meaningful blog post.\n\n" + transcript

    # ── Strategy 1: Gemini (produces great blogs) ──
    if use_llm:
        print("Attempting Gemini AI blog generation...")
        gemini_result = _generate_with_gemini(transcript, language, tone, content_format, audience, keywords)
        if gemini_result:
            return gemini_result
        print("Gemini unavailable or failed, trying Groq...")

    # ── Strategy 2: Groq / Llama 3 (free, fast, good quality) ──
    if use_llm:
        print("Attempting Groq (Llama 3) blog generation...")
        groq_result = _generate_with_groq(transcript, language, tone, content_format, audience, keywords)
        if groq_result:
            return groq_result
        print("Groq unavailable or failed, falling back to BART...")

    # ── Strategy 3: BART fallback (basic summarization) ──
    return _generate_with_bart(transcript, language)


def _generate_with_gemini(transcript: str, language: str, tone: str,
                          content_format: str, audience: str,
                          keywords: list[str]) -> str:
    """Generate a polished blog using Gemini API directly."""
    try:
        import google.generativeai as genai
        import time as _time

        api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            print("  ↳ No GEMINI_API_KEY found")
            return ""

        genai.configure(api_key=api_key)

        # Try models in order — 1.5-flash has higher free-tier limits
        models_to_try = ["gemini-1.5-flash", "gemini-2.0-flash-lite", "gemini-2.0-flash"]
        model = None
        for model_name in models_to_try:
            try:
                model = genai.GenerativeModel(model_name)
                print(f"  ↳ Using model: {model_name}")
                break
            except Exception:
                continue
        
        if model is None:
            print("  ↳ No Gemini model available")
            return ""

        # Build language instruction
        lang_map = {"en": "English", "ta": "Tamil (தமிழ்)", "hi": "Hindi", "es": "Spanish",
                    "fr": "French", "de": "German", "ja": "Japanese", "ko": "Korean"}
        lang_name = lang_map.get(language, "English")

        lang_instruction = ""
        if language != "en":
            lang_instruction = f"\n\n⚠️ CRITICAL: Write the ENTIRE blog in {lang_name}. Every word must be in {lang_name}."

        keyword_instruction = ""
        if keywords:
            keyword_instruction = f"\nNaturally weave these SEO keywords throughout: {', '.join(keywords)}"

        tone_descriptions = {
            "formal": "formal, professional, and structured",
            "casual": "casual, friendly, and conversational",
            "technical": "technical, detailed, and precise",
            "storytelling": "narrative-driven, engaging, and story-like",
            "genz": "Gen Z style with modern slang, emojis, short punchy sentences",
            "linkedin": "LinkedIn professional thought-leadership style",
            "academic": "academic, research-oriented, and scholarly",
            "humorous": "witty, entertaining, and light-hearted",
        }
        tone_desc = tone_descriptions.get(tone, f"{tone}")

        today = datetime.now().strftime("%B %d, %Y")

        prompt = f"""You are an expert blog writer. Based on this video transcript, write a comprehensive, 
well-structured, and engaging blog post.

VIDEO TRANSCRIPT:
{transcript[:6000]}

REQUIREMENTS:
1. Writing tone: {tone_desc}
2. Target audience: {audience} level readers
3. Format: {content_format}
4. Start with a compelling, catchy title using # (H1)
5. Add "*Published on {today} • Auto-generated from video content*" after the title
6. Write an engaging Introduction that hooks the reader
7. Create 4-6 detailed body sections with ## headings (H2)
8. Each section should have 2-3 paragraphs with real analysis, not just repeating the transcript
9. Add insights, context, and connecting ideas between sections
10. Include a "## 🔑 Key Takeaways" section with bullet points
11. End with a strong "## Conclusion" that ties everything together
12. Use markdown formatting: **bold**, bullet points, > blockquotes where appropriate
13. Aim for 800-1200 words of HIGH QUALITY writing
14. Do NOT just copy/paste transcript sentences — rewrite and analyze them{lang_instruction}{keyword_instruction}

End with:
---
*🤖 Generated by BlogForge AI — Whisper transcription + Gemini AI content generation*"""

        print("  ↳ Generating with Gemini AI...")
        
        # Retry logic for rate limits (free tier quota ~60s delay)
        for attempt in range(1):
            try:
                response = model.generate_content(
                    prompt,
                    generation_config={"max_output_tokens": 4096, "temperature": 0.7}
                )
                result = response.text.strip()

                if result and len(result) > 300:
                    print(f"  ↳ Gemini generated {len(result.split())} words ✓")
                    return result
                else:
                    print(f"  ↳ Gemini response too short ({len(result)} chars)")
                    return ""
            except Exception as api_err:
                err_str = str(api_err).lower()
                if "quota" in err_str or "rate" in err_str or "429" in err_str or "resource" in err_str:
                    wait = 60  # Gemini free-tier needs ~60s between retries
                    print(f"  ↳ Rate limited. Waiting {wait}s before retry {attempt + 2}/3...")
                    _time.sleep(wait)
                else:
                    raise api_err
        
        print("  ↳ Gemini exhausted retries")
        return ""

    except Exception as e:
        print(f"  ↳ Gemini error: {e}")
        return ""


def _build_blog_prompt(transcript: str, language: str, tone: str,
                      content_format: str, audience: str,
                      keywords: list[str]) -> str:
    """Build the blog generation prompt (shared by Gemini and Groq)."""
    lang_map = {"en": "English", "ta": "Tamil (தமிழ்)", "hi": "Hindi", "es": "Spanish",
                "fr": "French", "de": "German", "ja": "Japanese", "ko": "Korean"}
    lang_name = lang_map.get(language, "English")

    lang_instruction = ""
    if language != "en":
        lang_instruction = f"\n\n⚠️ CRITICAL: Write the ENTIRE blog in {lang_name}. Every word must be in {lang_name}."

    keyword_instruction = ""
    if keywords:
        keyword_instruction = f"\nNaturally weave these SEO keywords throughout: {', '.join(keywords)}"

    tone_descriptions = {
        "formal": "formal, professional, and structured",
        "casual": "casual, friendly, and conversational",
        "technical": "technical, detailed, and precise",
        "storytelling": "narrative-driven, engaging, and story-like",
        "genz": "Gen Z style with modern slang, emojis, short punchy sentences",
        "linkedin": "LinkedIn professional thought-leadership style",
        "academic": "academic, research-oriented, and scholarly",
        "humorous": "witty, entertaining, and light-hearted",
    }
    tone_desc = tone_descriptions.get(tone, f"{tone}")
    today = datetime.now().strftime("%B %d, %Y")

    return f"""You are an expert blog writer. Based on this video transcript, write a comprehensive, 
well-structured, and engaging blog post.

VIDEO TRANSCRIPT:
{transcript[:6000]}

REQUIREMENTS:
1. Writing tone: {tone_desc}
2. Target audience: {audience} level readers
3. Format: {content_format}
4. Start with a compelling, catchy title using # (H1)
5. Add "*Published on {today} • Auto-generated from video content*" after the title
6. Write an engaging Introduction that hooks the reader
7. Create 4-6 detailed body sections with ## headings (H2)
8. Each section should have 2-3 paragraphs with real analysis, not just repeating the transcript
9. Add insights, context, and connecting ideas between sections
10. Include a "## 🔑 Key Takeaways" section with bullet points
11. End with a strong "## Conclusion" that ties everything together
12. Use markdown formatting: **bold**, bullet points, > blockquotes where appropriate
13. Aim for 800-1200 words of HIGH QUALITY writing
14. Do NOT just copy/paste transcript sentences — rewrite and analyze them{lang_instruction}{keyword_instruction}

End with:
---
*🤖 Generated by BlogForge AI — Whisper transcription + AI content generation*"""


def _generate_with_groq(transcript: str, language: str, tone: str,
                        content_format: str, audience: str,
                        keywords: list[str]) -> str:
    """Generate a blog using Groq API (free-tier Llama 3)."""
    try:
        from groq import Groq

        api_key = os.getenv("GROQ_API_KEY", "")
        if not api_key:
            print("  ↳ No GROQ_API_KEY found")
            return ""

        client = Groq(api_key=api_key)

        prompt = _build_blog_prompt(transcript, language, tone, content_format, audience, keywords)

        # Try models in order — llama-3.3 is the best free option
        models_to_try = [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "gemma2-9b-it",
        ]

        for model_name in models_to_try:
            try:
                print(f"  ↳ Trying Groq model: {model_name}")
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": "You are an expert blog writer."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.7,
                    max_tokens=4096,
                )
                result = response.choices[0].message.content.strip()

                if result and len(result) > 300:
                    print(f"  ↳ Groq generated {len(result.split())} words ✓")
                    return result
                else:
                    print(f"  ↳ Response too short ({len(result)} chars), trying next model...")
            except Exception as model_err:
                err_str = str(model_err).lower()
                if "rate" in err_str or "limit" in err_str or "429" in err_str:
                    print(f"  ↳ {model_name} rate limited, trying next...")
                    continue
                else:
                    print(f"  ↳ {model_name} error: {model_err}")
                    continue

        print("  ↳ All Groq models failed")
        return ""

    except ImportError:
        print("  ↳ Groq package not installed (pip install groq)")
        return ""
    except Exception as e:
        print(f"  ↳ Groq error: {e}")
        return ""


def _generate_with_bart(transcript: str, language: str) -> str:
    """Fallback: generate blog using local BART summarization."""
    print("Loading HuggingFace BART model...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    model.eval()

    chunks = _chunk_text(transcript)
    print(f"Transcript split into {len(chunks)} section(s).")

    summaries = []
    for i, chunk in enumerate(chunks):
        print(f"  ↳ Summarizing section {i+1}/{len(chunks)}...")
        inputs = tokenizer(chunk, return_tensors="pt", max_length=1024, truncation=True)
        wc = len(chunk.split())
        with torch.no_grad():
            ids = model.generate(
                inputs["input_ids"],
                max_length=min(142, max(50, wc)),
                min_length=min(40, wc // 3),
                do_sample=False, num_beams=4, length_penalty=2.0,
            )
        summaries.append(tokenizer.decode(ids[0], skip_special_tokens=True))

    # Extract key points
    points = []
    for s in summaries:
        for sent in re.split(r'(?<=[.!?])\s+', s):
            if len(sent.split()) >= 5:
                points.append(sent.strip())

    title = re.split(r'(?<=[.!?])\s+', summaries[0])[0].rstrip(".")
    if len(title.split()) > 12:
        title = " ".join(title.split()[:12]) + "..."

    today = datetime.now().strftime("%B %d, %Y")

    lines = [f"# {title}", f"*Published on {today} • Auto-generated from video content*", "",
             "## Introduction", "",
             "This blog post was automatically generated from a video using local ML models.", ""]

    for idx, s in enumerate(summaries, 1):
        lines += [f"## Part {idx}: Detailed Analysis", "", s, ""]

    lines += ["## 🔑 Key Takeaways", ""]
    lines += [f"- {p}" for p in points]
    lines += ["", "## Conclusion", ""]

    if len(summaries) > 1:
        combined = " ".join(summaries)
        inputs = tokenizer(combined, return_tensors="pt", max_length=1024, truncation=True)
        with torch.no_grad():
            ids = model.generate(inputs["input_ids"], max_length=100, min_length=30,
                                 do_sample=False, num_beams=4, length_penalty=2.0)
        lines.append(tokenizer.decode(ids[0], skip_special_tokens=True))
    else:
        lines.append("The topics discussed provide valuable insights worth exploring further.")

    lines += ["", "---",
              "*🤖 Generated by BlogForge AI — Local ML models (Whisper + BART summarization)*"]

    blog = "\n".join(lines)

    if language != "en":
        try:
            from src.translator import translate
            blog = translate(blog, "en", language)
        except Exception:
            pass

    return blog

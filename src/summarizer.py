"""
Content Summarization Engine — Long content to summaries, key points extraction.
"""

import re


def summarize_with_bart(text: str, max_length: int = 142, min_length: int = 40) -> str:
    """Summarize text using the local BART model."""
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    import torch

    MODEL_NAME = "sshleifer/distilbart-cnn-12-6"
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    model.eval()

    inputs = tokenizer(text, return_tensors="pt", max_length=1024, truncation=True)
    word_count = len(text.split())
    adj_max = min(max_length, max(50, word_count))
    adj_min = min(min_length, word_count // 3)

    with torch.no_grad():
        ids = model.generate(
            inputs["input_ids"],
            max_length=adj_max,
            min_length=adj_min,
            do_sample=False,
            num_beams=4,
            length_penalty=2.0,
        )
    return tokenizer.decode(ids[0], skip_special_tokens=True)


def summarize(text: str, length: str = "medium", method: str = "auto") -> str:
    """
    Summarize content.
    length: 'brief' (1-2 sentences), 'medium' (paragraph), 'detailed' (multiple paragraphs)
    method: 'auto' (try LLM first, then BART), 'llm', 'bart'
    """
    length_instructions = {
        "brief": "Summarize in 1-2 concise sentences capturing the core message.",
        "medium": "Summarize in a clear paragraph (3-5 sentences) covering all main points.",
        "detailed": "Provide a comprehensive summary in 2-3 paragraphs, covering all major points and supporting details.",
    }

    instruction = length_instructions.get(length, length_instructions["medium"])

    if method in ("auto", "llm"):
        try:
            from src.llm_client import generate_text, is_llm_available
            if is_llm_available():
                prompt = f"{instruction}\n\nContent to summarize:\n{text}"
                result = generate_text(prompt, "You are an expert content summarizer.")
                if result:
                    return result
        except Exception:
            pass

    # Fallback to BART
    if method in ("auto", "bart"):
        try:
            max_len = {"brief": 60, "medium": 142, "detailed": 250}.get(length, 142)
            min_len = {"brief": 20, "medium": 40, "detailed": 80}.get(length, 40)
            return summarize_with_bart(text, max_length=max_len, min_length=min_len)
        except Exception as e:
            return f"Error during summarization: {e}"

    return text


def extract_key_points(text: str, max_points: int = 7) -> list[str]:
    """Extract key points as a bullet list."""
    try:
        from src.llm_client import generate_json, is_llm_available
        if is_llm_available():
            prompt = (
                f"Extract the {max_points} most important key points from this content. "
                "Each point should be a clear, concise sentence. "
                "Return as a JSON array of strings.\n\n"
                f"{text}"
            )
            result = generate_json(prompt)
            if isinstance(result, list):
                return result[:max_points]
    except Exception:
        pass

    # Fallback: extract first sentence from each paragraph
    paragraphs = text.split("\n\n")
    points = []
    for p in paragraphs:
        p = p.strip()
        if not p or p.startswith("#"):
            continue
        sentences = re.split(r'(?<=[.!?])\s+', p)
        if sentences:
            sent = sentences[0].strip()
            if len(sent.split()) >= 5:
                points.append(sent)
    return points[:max_points]


def generate_tldr(text: str) -> str:
    """Generate a TL;DR one-liner."""
    return summarize(text, length="brief")

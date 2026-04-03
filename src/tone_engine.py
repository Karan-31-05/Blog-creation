"""
Tone & Style Engine — Customize content tone and writing style.
"""

from typing import Optional

# Predefined tone profiles
TONE_PROFILES = {
    "formal": {
        "name": "Formal",
        "icon": "🎩",
        "description": "Professional, structured, academic tone",
        "prompt": "Rewrite in a formal, professional tone. Use proper grammar, avoid contractions, and maintain a scholarly voice.",
    },
    "casual": {
        "name": "Casual",
        "icon": "😎",
        "description": "Friendly, conversational, approachable",
        "prompt": "Rewrite in a casual, friendly, conversational tone. Use contractions, simple words, and feel approachable.",
    },
    "technical": {
        "name": "Technical",
        "icon": "⚙️",
        "description": "Detailed, precise, expert-level",
        "prompt": "Rewrite in a technical, detailed tone. Use precise terminology, include technical details, and write for an expert audience.",
    },
    "storytelling": {
        "name": "Storytelling",
        "icon": "📖",
        "description": "Narrative, engaging, story-driven",
        "prompt": "Rewrite as a compelling story/narrative. Use vivid descriptions, create a narrative arc, and engage the reader emotionally.",
    },
    "genz": {
        "name": "Gen Z Style",
        "icon": "🔥",
        "description": "Trendy, relatable, with modern slang",
        "prompt": "Rewrite in a Gen Z style. Use modern slang, emojis, short punchy sentences, and make it relatable to young adults. Keep it real and authentic.",
    },
    "linkedin": {
        "name": "LinkedIn Professional",
        "icon": "💼",
        "description": "Thought leadership, professional networking",
        "prompt": "Rewrite as a LinkedIn thought leadership post. Be insightful, professional yet personable, use short paragraphs, and end with a thought-provoking question or call to action.",
    },
    "academic": {
        "name": "Academic",
        "icon": "🎓",
        "description": "Research-oriented, scholarly, citation-ready",
        "prompt": "Rewrite in an academic/research paper style. Use formal language, passive voice where appropriate, structured arguments, and maintain objectivity.",
    },
    "humorous": {
        "name": "Humorous",
        "icon": "😂",
        "description": "Witty, entertaining, light-hearted",
        "prompt": "Rewrite with humor and wit. Add clever observations, light jokes, amusing analogies, while still conveying the information accurately.",
    },
}

# Audience level profiles
AUDIENCE_LEVELS = {
    "beginner": {
        "name": "Beginner",
        "icon": "🌱",
        "prompt": "Write for complete beginners. Use simple language, explain all terms, provide analogies, and avoid jargon.",
    },
    "intermediate": {
        "name": "Intermediate",
        "icon": "📈",
        "prompt": "Write for intermediate readers who have basic knowledge. Explain advanced concepts but don't over-simplify basics.",
    },
    "expert": {
        "name": "Expert",
        "icon": "🧠",
        "prompt": "Write for experts in the field. Use technical terminology, skip basic explanations, and focus on advanced insights.",
    },
}

# Content format profiles
CONTENT_FORMATS = {
    "blog": {
        "name": "Blog Post",
        "icon": "📝",
        "prompt": "Format as a blog post with engaging intro, clear sections with H2 headings, bullet points, and a strong conclusion.",
    },
    "article": {
        "name": "News Article",
        "icon": "📰",
        "prompt": "Format as a news article with inverted pyramid structure. Lead with the most important info, include quotes and facts.",
    },
    "story": {
        "name": "Story",
        "icon": "📖",
        "prompt": "Format as a narrative story with a beginning, middle, and end. Use descriptive language and create engagement.",
    },
    "report": {
        "name": "Report",
        "icon": "📊",
        "prompt": "Format as a formal report with executive summary, detailed sections, findings, and recommendations.",
    },
    "tutorial": {
        "name": "Tutorial",
        "icon": "🎯",
        "prompt": "Format as a step-by-step tutorial with numbered steps, code examples (if applicable), tips, and prerequisites.",
    },
    "listicle": {
        "name": "Listicle",
        "icon": "📋",
        "prompt": "Format as a numbered listicle. Each item should have a catchy heading and brief explanation.",
    },
}


def get_tone_profiles() -> dict:
    """Return all available tone profiles."""
    return TONE_PROFILES.copy()


def get_audience_levels() -> dict:
    """Return all audience level profiles."""
    return AUDIENCE_LEVELS.copy()


def get_content_formats() -> dict:
    """Return all content format profiles."""
    return CONTENT_FORMATS.copy()


def apply_tone(text: str, tone: str, custom_prompt: str = "") -> str:
    """
    Apply a tone/style to the text.
    tone: key from TONE_PROFILES, or 'custom' to use custom_prompt
    """
    from src.llm_client import generate_text

    if tone == "custom" and custom_prompt:
        system = f"You are an expert content writer. {custom_prompt}"
    elif tone in TONE_PROFILES:
        system = f"You are an expert content writer. {TONE_PROFILES[tone]['prompt']}"
    else:
        return text

    prompt = f"Rewrite this content maintaining all the key information:\n\n{text}"
    result = generate_text(prompt, system)
    return result if result else text


def apply_audience_level(text: str, level: str) -> str:
    """Adjust content for a specific audience level."""
    if level not in AUDIENCE_LEVELS:
        return text

    from src.llm_client import generate_text

    system = f"You are an expert content adapter. {AUDIENCE_LEVELS[level]['prompt']}"
    prompt = f"Adapt this content for the target audience:\n\n{text}"
    result = generate_text(prompt, system)
    return result if result else text


def apply_format(text: str, format_key: str) -> str:
    """Reformat content into a specific format (blog, article, report, etc)."""
    if format_key not in CONTENT_FORMATS:
        return text

    from src.llm_client import generate_text

    system = f"You are an expert content formatter. {CONTENT_FORMATS[format_key]['prompt']}"
    prompt = f"Reformat this content:\n\n{text}"
    result = generate_text(prompt, system)
    return result if result else text


def detect_tone(text: str) -> str:
    """Detect the current tone of the text."""
    from src.llm_client import generate_text

    prompt = (
        "Analyze the tone of this text and respond with exactly ONE word from this list: "
        "formal, casual, technical, storytelling, genz, linkedin, academic, humorous\n\n"
        f"{text[:1000]}"
    )
    result = generate_text(prompt)
    result = result.strip().lower() if result else "casual"
    # Match to known tone
    for key in TONE_PROFILES:
        if key in result:
            return key
    return "casual"

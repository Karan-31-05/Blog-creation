"""
AI Topic Generator — Suggests trending blog ideas and generates outlines.
"""


NICHES = {
    "tech": "Technology, AI, Programming, Software, Gadgets",
    "health": "Health, Wellness, Fitness, Mental Health, Nutrition",
    "finance": "Finance, Investing, Personal Finance, Cryptocurrency, Economy",
    "education": "Education, Learning, Online Courses, Career Development",
    "marketing": "Digital Marketing, SEO, Social Media, Content Marketing",
    "lifestyle": "Lifestyle, Travel, Food, Fashion, Home",
    "science": "Science, Space, Physics, Biology, Environment",
    "business": "Business, Startups, Entrepreneurship, Leadership",
    "entertainment": "Movies, Music, Gaming, Pop Culture",
    "sports": "Sports, Fitness, Athletics, Training",
}


def get_niches() -> dict:
    """Return available niche categories."""
    return NICHES.copy()


def generate_topics(niche: str = "tech", count: int = 10, style: str = "trending") -> list[dict]:
    """
    Generate blog topic ideas for a given niche.
    Returns list of {"title": str, "description": str, "difficulty": str}
    """
    try:
        from src.llm_client import generate_json

        niche_desc = NICHES.get(niche, niche)
        style_desc = {
            "trending": "currently trending and timely",
            "evergreen": "evergreen topics that are always relevant",
            "controversial": "thought-provoking and debatable",
            "beginner": "beginner-friendly educational topics",
            "advanced": "deep-dive advanced topics for experts",
        }.get(style, "interesting and engaging")

        prompt = (
            f"Generate {count} {style_desc} blog topic ideas for the niche: {niche_desc}\n\n"
            "For each topic, provide:\n"
            "- title: A catchy, SEO-friendly blog title\n"
            "- description: One sentence explaining what the blog would cover\n"
            "- difficulty: 'beginner', 'intermediate', or 'advanced'\n\n"
            "Return as a JSON array of objects with keys: title, description, difficulty"
        )
        result = generate_json(prompt)
        if isinstance(result, list):
            return result[:count]
    except Exception:
        pass

    # Fallback: static suggestions
    return [
        {"title": f"Top 10 {niche.title()} Trends to Watch", "description": f"An overview of the latest trends in {niche}", "difficulty": "beginner"},
        {"title": f"The Complete Guide to {niche.title()}", "description": f"Everything you need to know about {niche}", "difficulty": "intermediate"},
        {"title": f"How {niche.title()} Is Changing the World", "description": f"The impact of {niche} on modern life", "difficulty": "beginner"},
    ]


def generate_outline(topic: str) -> dict:
    """
    Generate a detailed blog outline for a given topic.
    Returns {"title": str, "sections": [{"heading": str, "points": [str]}]}
    """
    try:
        from src.llm_client import generate_json

        prompt = (
            f"Generate a detailed blog outline for the topic: '{topic}'\n\n"
            "Provide:\n"
            "- title: An optimized blog title\n"
            "- introduction: A brief intro description\n"
            "- sections: Array of 4-6 sections, each with:\n"
            "  - heading: Section heading (H2 level)\n"
            "  - points: Array of 3-4 key points to cover\n"
            "- conclusion: Brief conclusion description\n\n"
            "Return as a JSON object."
        )
        result = generate_json(prompt)
        if isinstance(result, dict):
            return result
    except Exception:
        pass

    return {
        "title": topic,
        "introduction": f"An introduction to {topic}",
        "sections": [
            {"heading": "Overview", "points": ["Main concepts", "Key definitions"]},
            {"heading": "Deep Dive", "points": ["Detailed analysis", "Examples"]},
            {"heading": "Conclusion", "points": ["Summary", "Next steps"]},
        ],
    }


def generate_blog_from_topic(topic: str, tone: str = "casual", language: str = "en",
                             audience: str = "intermediate", format_type: str = "blog",
                             keywords: list[str] = None) -> str:
    """
    Generate a complete blog post from a topic using LLM.
    """
    try:
        from src.llm_client import generate_text

        keyword_str = f"\nNaturally integrate these keywords: {', '.join(keywords)}" if keywords else ""
        prompt = (
            f"Write a comprehensive, well-structured {format_type} about: {topic}\n\n"
            f"Tone: {tone}\n"
            f"Target audience: {audience} level\n"
            f"Language: {language}\n"
            f"{keyword_str}\n\n"
            "Requirements:\n"
            "- Start with an engaging title (H1 with #)\n"
            "- Include an introduction\n"
            "- Have 4-6 detailed sections with H2 headings\n"
            "- Use bullet points, examples, and explanations\n"
            "- Include key takeaways\n"
            "- End with a strong conclusion\n"
            "- Format in Markdown\n"
            "- Aim for 800-1200 words\n"
        )
        result = generate_text(prompt, "You are an expert content writer who creates engaging, well-researched blog posts.")
        return result if result else f"# {topic}\n\nFailed to generate content. Please check your API key."
    except Exception as e:
        return f"# {topic}\n\nError: {e}"

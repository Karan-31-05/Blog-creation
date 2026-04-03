"""
Content Adapter — Convert blog posts to different platform formats.
Blog → Twitter Thread, LinkedIn Post, Summary Card, etc.
"""


def blog_to_twitter_thread(content: str, max_tweets: int = 10) -> list[str]:
    """Convert a blog post into a Twitter/X thread."""
    try:
        from src.llm_client import generate_json

        prompt = (
            f"Convert this blog post into a Twitter thread ({max_tweets} tweets max).\n\n"
            "Rules:\n"
            "- First tweet should be a hook that grabs attention\n"
            "- Each tweet must be under 280 characters\n"
            "- Use emojis for engagement\n"
            "- Add thread numbering (1/, 2/, etc.)\n"
            "- Last tweet should be a CTA or summary\n"
            "- Return as a JSON array of strings (each string is one tweet)\n\n"
            f"Blog content:\n{content[:3000]}"
        )
        result = generate_json(prompt)
        if isinstance(result, list):
            return result[:max_tweets]
    except Exception:
        pass

    # Fallback: simple splitting
    import re
    sentences = re.split(r'(?<=[.!?])\s+', content)
    sentences = [s.strip() for s in sentences if s.strip() and not s.startswith('#')]
    tweets = []
    for i, s in enumerate(sentences[:max_tweets], 1):
        tweet = f"{i}/ {s}"
        if len(tweet) > 280:
            tweet = tweet[:277] + "..."
        tweets.append(tweet)
    return tweets


def blog_to_linkedin(content: str) -> str:
    """Convert a blog post into a LinkedIn post."""
    try:
        from src.llm_client import generate_text

        prompt = (
            "Convert this blog post into a LinkedIn post.\n\n"
            "Rules:\n"
            "- Start with a strong hook/opening line\n"
            "- Use short paragraphs (1-3 lines each)\n"
            "- Include bullet points for key insights\n"
            "- Add relevant hashtags at the end\n"
            "- Professional but personable tone\n"
            "- End with a question to encourage engagement\n"
            "- Keep it under 1300 characters\n\n"
            f"Blog content:\n{content[:3000]}"
        )
        result = generate_text(prompt)
        return result if result else content[:1300]
    except Exception:
        return content[:1300]


def blog_to_summary_card(content: str) -> dict:
    """Create a summary card from blog content."""
    try:
        from src.llm_client import generate_json

        prompt = (
            "Create a summary card from this blog content.\n\n"
            "Return a JSON object with:\n"
            "- title: Catchy title (max 60 chars)\n"
            "- subtitle: Brief subtitle (max 100 chars)\n"
            "- key_points: Array of 3-5 key points (short strings)\n"
            "- cta: Call to action text\n"
            "- tags: Array of 3-5 relevant tags\n\n"
            f"Blog content:\n{content[:3000]}"
        )
        result = generate_json(prompt)
        if isinstance(result, dict):
            return result
    except Exception:
        pass

    return {
        "title": "Blog Summary",
        "subtitle": content[:100],
        "key_points": ["Key point 1", "Key point 2", "Key point 3"],
        "cta": "Read the full post!",
        "tags": ["blog"],
    }


def blog_to_email_newsletter(content: str) -> str:
    """Convert blog to email newsletter format."""
    try:
        from src.llm_client import generate_text

        prompt = (
            "Convert this blog post into an email newsletter format.\n\n"
            "Rules:\n"
            "- Start with a greeting\n"
            "- Provide a brief intro of what's covered\n"
            "- Highlight 3-5 key takeaways\n"
            "- Include a 'Read More' CTA\n"
            "- End with a friendly sign-off\n"
            "- Keep it concise and scannable\n\n"
            f"Blog content:\n{content[:3000]}"
        )
        result = generate_text(prompt)
        return result if result else content
    except Exception:
        return content

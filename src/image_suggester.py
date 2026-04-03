"""
AI Image Suggester — Suggests relevant images for blog sections.
Uses Unsplash/Pexels search terms and provides placeholder URLs.
"""

import re


def suggest_images(content: str, num_suggestions: int = 5) -> list[dict]:
    """
    Analyze blog content and suggest images for each section.
    Returns list of {"section": str, "search_query": str, "description": str, "url": str}
    """
    try:
        from src.llm_client import generate_json

        prompt = (
            f"Analyze this blog content and suggest {num_suggestions} images that would enhance it.\n\n"
            "For each suggestion, provide:\n"
            "- section: Which part of the blog it belongs to\n"
            "- search_query: A search query to find the image on Unsplash/Pexels\n"
            "- description: What the image should depict\n"
            "- alt_text: Accessibility alt text for the image\n\n"
            "Return as a JSON array of objects.\n\n"
            f"Blog content:\n{content[:3000]}"
        )
        result = generate_json(prompt)
        if isinstance(result, list):
            # Add Unsplash URLs
            for item in result:
                query = item.get("search_query", "blog").replace(" ", "+")
                item["url"] = f"https://source.unsplash.com/800x400/?{query}"
            return result[:num_suggestions]
    except Exception:
        pass

    # Fallback: extract headings and create generic suggestions
    headings = re.findall(r'^#{1,3}\s+(.+)$', content, re.MULTILINE)
    suggestions = []
    for heading in headings[:num_suggestions]:
        query = heading.lower().replace(" ", "+")[:50]
        suggestions.append({
            "section": heading,
            "search_query": heading.lower(),
            "description": f"Image related to {heading}",
            "alt_text": heading,
            "url": f"https://source.unsplash.com/800x400/?{query}",
        })
    return suggestions


def get_unsplash_url(query: str, width: int = 800, height: int = 400) -> str:
    """Get an Unsplash image URL for a search query."""
    q = query.replace(" ", "+")
    return f"https://source.unsplash.com/{width}x{height}/?{q}"

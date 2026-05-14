"""
Blog Dataset Scraper — English & Tamil
======================================
Scrapes blog posts from multiple public sources to build a reference dataset
for evaluating the Video-to-Blog pipeline (ROUGE, BLEU metrics).

Usage:
    python scrape_blogs.py
    python scrape_blogs.py --lang en --max 50
    python scrape_blogs.py --lang ta --max 30
    python scrape_blogs.py --lang both --max 40 --output data/blogs_dataset.json

Output (data/blogs_dataset.json):
    [
      {
        "id": "en_001",
        "language": "en",
        "source": "medium",
        "title": "...",
        "url": "...",
        "content": "...",
        "word_count": 850,
        "scraped_at": "2026-05-11T..."
      },
      ...
    ]
"""

import argparse
import json
import os
import random
import re
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse

# ── Optional deps (install only what's available) ─────────────────────────────
try:
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("⚠  requests not found — install it: pip install requests")

try:
    from bs4 import BeautifulSoup
    HAS_BS4 = True
except ImportError:
    HAS_BS4 = False
    print("⚠  beautifulsoup4 not found — install it: pip install beautifulsoup4")

try:
    from newspaper import Article
    HAS_NEWSPAPER = True
except ImportError:
    HAS_NEWSPAPER = False
    # newspaper3k is optional; we fall back to raw BS4 parsing

# ──────────────────────────────────────────────────────────────────────────────
# Rotating user-agents so sites don't block us
# ──────────────────────────────────────────────────────────────────────────────
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.3 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:124.0) Gecko/20100101 Firefox/124.0",
]

# ──────────────────────────────────────────────────────────────────────────────
# Source catalogue
# Each entry: { "url": str, "lang": "en"|"ta", "source": str, "type": str }
# type = "rss" | "sitemap" | "list" | "direct"
# ──────────────────────────────────────────────────────────────────────────────
SOURCES = {
    # ── ENGLISH ──────────────────────────────────────────────────────────────
    "en": [
        # Medium RSS feeds (technology / science — no login needed for RSS)
        {"url": "https://medium.com/feed/topic/technology",      "source": "medium_tech",    "type": "rss"},
        {"url": "https://medium.com/feed/topic/artificial-intelligence", "source": "medium_ai", "type": "rss"},
        {"url": "https://medium.com/feed/topic/science",         "source": "medium_sci",     "type": "rss"},
        # Dev.to public API
        {"url": "https://dev.to/api/articles?per_page=30&top=7", "source": "devto",          "type": "devto_api"},
        {"url": "https://dev.to/api/articles?per_page=30&tag=python&top=7", "source": "devto_python", "type": "devto_api"},
        # HackerNoon RSS
        {"url": "https://hackernoon.com/feed",                   "source": "hackernoon",     "type": "rss"},
        # Towards Data Science RSS
        {"url": "https://towardsdatascience.com/feed",           "source": "tds",            "type": "rss"},
        # The Verge — tech blog
        {"url": "https://www.theverge.com/rss/index.xml",        "source": "theverge",       "type": "rss"},
        # TechCrunch RSS
        {"url": "https://techcrunch.com/feed/",                  "source": "techcrunch",     "type": "rss"},
        # MIT News RSS
        {"url": "https://news.mit.edu/rss/topic/artificial-intelligence2", "source": "mit_news", "type": "rss"},
        # Wired RSS
        {"url": "https://www.wired.com/feed/rss",                "source": "wired",          "type": "rss"},
    ],

    # ── TAMIL ────────────────────────────────────────────────────────────────
    "ta": [
        # Vikatan — largest Tamil digital magazine
        {"url": "https://www.vikatan.com/rss/all.xml",           "source": "vikatan",        "type": "rss"},
        # Dinamalar news RSS
        {"url": "https://www.dinamalar.com/rss.asp",             "source": "dinamalar",      "type": "rss"},
        # Tamil BBC RSS
        {"url": "https://feeds.bbci.co.uk/tamil/rss.xml",        "source": "bbc_tamil",      "type": "rss"},
        # Tamil One India
        {"url": "https://tamil.oneindia.com/rss/tamil-news.xml", "source": "oneindia_ta",   "type": "rss"},
        # Tamil Hindu
        {"url": "https://www.thehindu.com/tamil/rss/feeds/",     "source": "hindu_tamil",    "type": "rss"},
        # Keetru Tamil magazine
        {"url": "https://www.keetru.com/feed/",                  "source": "keetru",         "type": "rss"},
        # TamilWin
        {"url": "https://tamilwin.com/feed/",                    "source": "tamilwin",       "type": "rss"},
        # Puthiyathalaimurai
        {"url": "https://www.puthiyathalaimurai.com/rss.xml",    "source": "puthiyathalai",  "type": "rss"},
        # Kalvimalar education Tamil
        {"url": "https://www.kalvimalar.dinamalar.com/rss.asp",  "source": "kalvimalar",     "type": "rss"},
        # Direct article pages (fallback list)
        {"url": "https://feeds.bbci.co.uk/tamil/rss.xml",        "source": "bbc_tamil_2",   "type": "rss"},
    ],
}

# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _session() -> "requests.Session":
    """Return a requests Session with retry logic and a random UA."""
    s = requests.Session()
    retry = Retry(total=3, backoff_factor=1,
                  status_forcelist=[429, 500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retry)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    s.headers.update({
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-US,en;q=0.9,ta;q=0.8",
    })
    return s


def _clean_text(raw: str) -> str:
    """Strip HTML tags, extra whitespace, and boilerplate noise."""
    if not raw:
        return ""
    # Remove HTML
    raw = re.sub(r"<[^>]+>", " ", raw)
    # Remove JS/CSS artifacts
    raw = re.sub(r"\{[^}]{0,200}\}", " ", raw)
    # Collapse whitespace
    raw = re.sub(r"\s+", " ", raw).strip()
    return raw


def _word_count(text: str) -> int:
    return len(text.split())


def _is_valid_article(text: str, lang: str, min_words: int = 80) -> bool:
    """Basic quality filter."""
    if not text or _word_count(text) < min_words:
        return False
    # For Tamil, ensure some Tamil Unicode characters exist
    if lang == "ta":
        tamil_chars = len(re.findall(r"[\u0B80-\u0BFF]", text))
        if tamil_chars < 30:
            return False
    return True


# ──────────────────────────────────────────────────────────────────────────────
# Article extractors
# ──────────────────────────────────────────────────────────────────────────────

def _extract_with_newspaper(url: str) -> dict:
    """Use newspaper3k for clean article extraction."""
    try:
        art = Article(url, language="ta" if "tamil" in url.lower() else "en")
        art.download()
        art.parse()
        return {
            "title": art.title or "",
            "content": art.text or "",
        }
    except Exception:
        return {}


def _extract_with_bs4(url: str, session: "requests.Session") -> dict:
    """Fallback: raw BeautifulSoup extraction."""
    try:
        resp = session.get(url, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        # Title
        title = ""
        for tag in ["h1", "title"]:
            el = soup.find(tag)
            if el:
                title = el.get_text(strip=True)
                break

        # Content — try common article containers
        content = ""
        for selector in ["article", "main", '[role="main"]',
                          ".post-content", ".entry-content", ".article-body",
                          ".content", "#content", ".story-body"]:
            el = soup.select_one(selector)
            if el:
                content = el.get_text(separator=" ", strip=True)
                break

        if not content:
            # Last resort: body text
            body = soup.find("body")
            content = body.get_text(separator=" ", strip=True) if body else ""

        return {"title": title, "content": _clean_text(content)}
    except Exception as e:
        print(f"    ✗ bs4 error for {url}: {e}")
        return {}


def _fetch_article(url: str, session: "requests.Session") -> dict:
    """Try newspaper3k first, fall back to bs4."""
    result = {}
    if HAS_NEWSPAPER:
        result = _extract_with_newspaper(url)
    if not result.get("content") and HAS_BS4:
        result = _extract_with_bs4(url, session)
    return result


# ──────────────────────────────────────────────────────────────────────────────
# Feed parsers
# ──────────────────────────────────────────────────────────────────────────────

def _parse_rss(feed_url: str, session: "requests.Session") -> list[str]:
    """Return a list of article URLs from an RSS/Atom feed."""
    urls = []
    try:
        resp = session.get(feed_url, timeout=20)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, "xml")

        # RSS 2.0 <item><link>
        for item in soup.find_all("item"):
            link = item.find("link")
            if link:
                text = link.get_text(strip=True) or link.next_sibling
                if text and text.startswith("http"):
                    urls.append(text.strip())

        # Atom <entry><link href="...">
        if not urls:
            for entry in soup.find_all("entry"):
                link = entry.find("link")
                if link and link.get("href", "").startswith("http"):
                    urls.append(link["href"])

    except Exception as e:
        print(f"  ✗ RSS parse error for {feed_url}: {e}")
    return urls


def _parse_devto_api(api_url: str, session: "requests.Session") -> list[dict]:
    """
    Parse Dev.to public API — returns list of {title, url, content} dicts
    directly (no per-article fetch needed for short articles).
    """
    articles = []
    try:
        resp = session.get(api_url, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        for item in data:
            body = item.get("body_markdown") or item.get("description") or ""
            articles.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": _clean_text(body),
            })
    except Exception as e:
        print(f"  ✗ Dev.to API error for {api_url}: {e}")
    return articles


# ──────────────────────────────────────────────────────────────────────────────
# Main scraper
# ──────────────────────────────────────────────────────────────────────────────

def scrape_language(lang: str, max_per_source: int, session: "requests.Session") -> list[dict]:
    """Scrape blogs for a given language code ('en' or 'ta')."""
    results = []
    sources = SOURCES.get(lang, [])
    id_counter = 1
    lang_label = "English" if lang == "en" else "Tamil"

    print(f"\n{'='*60}")
    print(f"  Scraping {lang_label} blogs  ({len(sources)} sources)")
    print(f"{'='*60}")

    for src in sources:
        url = src["url"]
        source_name = src["source"]
        src_type = src["type"]
        articles_from_source = 0

        print(f"\n▶ [{source_name}] {url}")

        try:
            # ── Dev.to JSON API ──────────────────────────────────────────────
            if src_type == "devto_api":
                items = _parse_devto_api(url, session)
                for item in items[:max_per_source]:
                    content = item.get("content", "")
                    if not _is_valid_article(content, lang, min_words=60):
                        continue
                    entry = {
                        "id": f"{lang}_{id_counter:04d}",
                        "language": lang,
                        "source": source_name,
                        "title": item.get("title", ""),
                        "url": item.get("url", ""),
                        "content": content,
                        "word_count": _word_count(content),
                        "scraped_at": datetime.utcnow().isoformat() + "Z",
                    }
                    results.append(entry)
                    id_counter += 1
                    articles_from_source += 1
                    print(f"  ✓ {entry['id']} — {entry['title'][:60]} ({entry['word_count']} words)")

            # ── RSS / Atom feed ──────────────────────────────────────────────
            elif src_type == "rss":
                article_urls = _parse_rss(url, session)
                print(f"  Found {len(article_urls)} links in feed")

                for art_url in article_urls[:max_per_source]:
                    if articles_from_source >= max_per_source:
                        break

                    print(f"  → Fetching: {art_url[:80]}")
                    time.sleep(random.uniform(1.0, 2.5))  # polite delay

                    data = _fetch_article(art_url, session)
                    content = data.get("content", "")

                    if not _is_valid_article(content, lang):
                        print(f"    ✗ skipped (too short or no Tamil chars)")
                        continue

                    entry = {
                        "id": f"{lang}_{id_counter:04d}",
                        "language": lang,
                        "source": source_name,
                        "title": data.get("title", ""),
                        "url": art_url,
                        "content": content,
                        "word_count": _word_count(content),
                        "scraped_at": datetime.utcnow().isoformat() + "Z",
                    }
                    results.append(entry)
                    id_counter += 1
                    articles_from_source += 1
                    print(f"  ✓ {entry['id']} — {entry['title'][:60]} ({entry['word_count']} words)")

        except KeyboardInterrupt:
            print("\n⚠  Interrupted by user — saving what we have...")
            break
        except Exception as e:
            print(f"  ✗ Source error: {e}")
            continue

        print(f"  → {articles_from_source} articles collected from [{source_name}]")

    return results


# ──────────────────────────────────────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Scrape English & Tamil blog posts for dataset creation"
    )
    parser.add_argument("--lang", choices=["en", "ta", "both"], default="both",
                        help="Language to scrape (default: both)")
    parser.add_argument("--max", type=int, default=15,
                        help="Max articles per source (default: 15)")
    parser.add_argument("--output", default="data/blogs_dataset.json",
                        help="Output JSON file path (default: data/blogs_dataset.json)")
    args = parser.parse_args()

    if not HAS_REQUESTS or not HAS_BS4:
        print("\n❌ Missing required packages. Run:")
        print("   pip install requests beautifulsoup4 lxml")
        print("   pip install newspaper3k   # optional but improves quality")
        return

    # Create output directory
    os.makedirs(os.path.dirname(args.output) if os.path.dirname(args.output) else ".", exist_ok=True)

    session = _session()
    all_articles = []

    langs_to_scrape = ["en", "ta"] if args.lang == "both" else [args.lang]

    for lang in langs_to_scrape:
        articles = scrape_language(lang, args.max, session)
        all_articles.extend(articles)

    # Save
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(all_articles, f, ensure_ascii=False, indent=2)

    # Summary
    en_count = sum(1 for a in all_articles if a["language"] == "en")
    ta_count = sum(1 for a in all_articles if a["language"] == "ta")
    total_words = sum(a["word_count"] for a in all_articles)

    print(f"\n{'='*60}")
    print(f"  ✅ SCRAPING COMPLETE")
    print(f"{'='*60}")
    print(f"  English articles : {en_count}")
    print(f"  Tamil articles   : {ta_count}")
    print(f"  Total articles   : {len(all_articles)}")
    print(f"  Total words      : {total_words:,}")
    print(f"  Output file      : {args.output}")
    print(f"{'='*60}\n")

    # Also save a summary CSV for quick review
    csv_path = args.output.replace(".json", "_summary.csv")
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("id,language,source,word_count,title,url\n")
        for a in all_articles:
            title_safe = a["title"].replace('"', "'")
            f.write(f'{a["id"]},{a["language"]},{a["source"]},{a["word_count"]},"{title_safe}",{a["url"]}\n')
    print(f"  Summary CSV      : {csv_path}\n")


if __name__ == "__main__":
    main()

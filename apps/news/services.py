import hashlib
import re
from email.utils import parsedate_to_datetime

import feedparser

from apps.news.models import Article

CATEGORY_FEEDS = {
    "technology": "https://news.google.com/rss/search?q=technology&hl=ru&gl=RU&ceid=RU:ru",
    "business": "https://news.google.com/rss/search?q=business&hl=ru&gl=RU&ceid=RU:ru",
    "science": "https://news.google.com/rss/search?q=science&hl=ru&gl=RU&ceid=RU:ru",
    "sports": "https://news.google.com/rss/search?q=sports&hl=ru&gl=RU&ceid=RU:ru",
    "politics": "https://news.google.com/rss/search?q=politics&hl=ru&gl=RU&ceid=RU:ru",
}


def build_short_summary(text: str) -> str:
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if not clean:
        return "Краткое описание недоступно."
    sentences = re.split(r"(?<=[.!?])\s+", clean)
    sentences = [s.strip() for s in sentences if s.strip()]
    if not sentences:
        return clean[:280]
    return " ".join(sentences[:3])


def fetch_news_for_category(category: str, limit: int = 25):
    feed_url = CATEGORY_FEEDS.get(category)
    if not feed_url:
        return []
    parsed = feedparser.parse(feed_url)
    result = []
    for entry in parsed.entries[:limit]:
        title = (entry.get("title") or "").strip()
        link = (entry.get("link") or "").strip()
        description = (entry.get("summary") or "").strip()
        source = (entry.get("source", {}) or {}).get("title", "Unknown")
        if not title or not link:
            continue
        published_at = None
        if entry.get("published"):
            try:
                published_at = parsedate_to_datetime(entry["published"])
            except Exception:
                published_at = None
        result.append(
            {
                "title": title,
                "url": link,
                "source": source,
                "category": category,
                "published_at": published_at,
                "summary": build_short_summary(description or title),
                "content_hash": hashlib.sha256(f"{title}|{link}".encode("utf-8")).hexdigest(),
            }
        )
    return result


def refresh_categories(categories):
    added = 0
    for category in categories:
        items = fetch_news_for_category(category)
        for item in items:
            obj, created = Article.objects.update_or_create(
                url=item["url"],
                defaults=item,
            )
            if created:
                added += 1
    return added

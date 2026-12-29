import re
import html
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
from bs4 import BeautifulSoup


class ArticleProcessor:
    def __init__(self):
        self.duplicates_removed = 0

    def clean_description(self, value):
        if not value:
            return ""
        text = BeautifulSoup(str(value), "html.parser").get_text(" ", strip=True)
        text = html.unescape(text)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:600]

    def safe_url(self, url):
        if not url:
            return ""
        parsed = urlparse(url.strip())
        return url.strip() if parsed.scheme in ("http", "https") and parsed.netloc else ""

    def parse_date(self, article):
        published = article.get("published")
        parsed_struct = article.get("published_struct")
        if parsed_struct:
            try:
                return datetime(*parsed_struct[:6], tzinfo=timezone.utc)
            except (TypeError, ValueError):
                pass
        if published:
            try:
                parsed = parsedate_to_datetime(str(published))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                return parsed.astimezone(timezone.utc)
            except (TypeError, ValueError, OverflowError):
                pass
        return None

    def normalize(self, raw_articles, lookback_days=3):
        cutoff = datetime.now(timezone.utc) - timedelta(days=lookback_days)
        normalized = []
        seen_urls = set()
        seen_titles = set()
        self.duplicates_removed = 0
        for raw in raw_articles:
            title = BeautifulSoup(str(raw.get("title", "")), "html.parser").get_text(" ", strip=True)
            title = html.unescape(title)
            title = re.sub(r"\s+", " ", title).strip()
            url = self.safe_url(raw.get("url"))
            if not title or not url:
                continue
            url_key = url.lower().rstrip("/")
            title_key = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
            if url_key in seen_urls or title_key in seen_titles:
                self.duplicates_removed += 1
                continue
            published = self.parse_date(raw)
            if published and published < cutoff:
                continue
            seen_urls.add(url_key)
            seen_titles.add(title_key)
            normalized.append({
                "title": title,
                "description": self.clean_description(raw.get("description")),
                "url": url,
                "source_name": raw.get("source_name", "Unknown"),
                "published_at": published.isoformat() if published else None,
                "published_datetime": published,
            })
        return normalized


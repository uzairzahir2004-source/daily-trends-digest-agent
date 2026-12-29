import time
import requests
import feedparser


class RSSService:
    def __init__(self, feeds, timeout=12):
        self.feeds = feeds
        self.timeout = timeout

    def fetch_all(self):
        articles = []
        statuses = []
        for feed in self.feeds:
            try:
                response = requests.get(
                    feed["url"], timeout=self.timeout,
                    headers={"User-Agent": "Daily-Trends-Digest-Agent/1.0"},
                )
                response.raise_for_status()
                parsed = feedparser.parse(response.content)
                if parsed.bozo and not parsed.entries:
                    raise ValueError("Malformed RSS response")
                entries = parsed.entries[:30]
                for entry in entries:
                    articles.append({
                        "title": getattr(entry, "title", "").strip(),
                        "description": getattr(entry, "summary", getattr(entry, "description", "")),
                        "url": getattr(entry, "link", "").strip(),
                        "source_name": feed["name"],
                        "published": getattr(entry, "published", getattr(entry, "updated", "")),
                        "published_struct": getattr(entry, "published_parsed", getattr(entry, "updated_parsed", None)),
                    })
                statuses.append({
                    "name": feed["name"], "url": feed["url"], "success": True,
                    "article_count": len(entries), "error": "",
                    "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                })
            except (requests.RequestException, ValueError) as exc:
                statuses.append({
                    "name": feed["name"], "url": feed["url"], "success": False,
                    "article_count": 0, "error": str(exc),
                    "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                })
            except Exception as exc:
                statuses.append({
                    "name": feed["name"], "url": feed["url"], "success": False,
                    "article_count": 0, "error": f"Unexpected feed error: {exc}",
                    "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                })
        return articles, statuses


import re
from datetime import datetime, timezone


TOPICS = {
    "Artificial Intelligence": [
        "ai", "artificial intelligence", "machine learning", "llm", "generative",
        "openai", "anthropic", "copilot", "model", "automation",
    ],
    "Cybersecurity": ["security", "cyber", "malware", "vulnerability", "ransomware", "breach"],
    "Semiconductors": ["chip", "semiconductor", "gpu", "nvidia", "intel", "amd"],
    "Consumer Technology": ["phone", "laptop", "device", "smartphone", "console", "gadget"],
    "Software Development": ["developer", "github", "open source", "software", "programming", "code"],
    "Business and Startups": ["startup", "funding", "acquisition", "investment", "ipo", "revenue"],
    "Policy and Regulation": ["regulation", "policy", "eu", "law", "antitrust", "government"],
}


class RankingService:
    def classify(self, article):
        haystack = f"{article['title']} {article['description']}".lower()
        for category, terms in TOPICS.items():
            if any(re.search(r"\b" + re.escape(term) + r"\b", haystack) for term in terms):
                return category
        return "Technology"

    def rank(self, articles):
        now = datetime.now(timezone.utc)
        ranked = []
        for article in articles:
            category = self.classify(article)
            haystack = f"{article['title']} {article['description']}".lower()
            relevance = sum(
                3 for category_terms in TOPICS.values()
                for term in category_terms
                if term in haystack
            )
            recency = 0
            published = article.get("published_datetime")
            if published:
                hours = max(0, (now - published).total_seconds() / 3600)
                recency = max(0, 24 - hours / 2)
            source_quality = {"MIT Technology Review": 8, "Ars Technica": 7,
                              "The Verge": 6, "TechCrunch": 6, "WIRED": 7}.get(
                                  article["source_name"], 4)
            article = dict(article)
            article["category"] = category
            article["score"] = round(relevance + recency + source_quality, 2)
            ranked.append(article)
        ranked.sort(key=lambda item: (item["score"], item["published_datetime"] or now),
                   reverse=True)
        return ranked


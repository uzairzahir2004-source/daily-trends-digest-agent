from datetime import datetime, timezone
from services.rss_service import RSSService
from services.article_processor import ArticleProcessor
from services.ranking_service import RankingService
from agents.summarizer import Summarizer
from agents.content_ideas import ContentIdeas
from database.db import Database


class NewsAgent:
    def __init__(self, feeds, database, brand_name, industry,
                 lookback_days=3, ollama_url=None, ollama_model=None, timeout=12):
        self.rss = RSSService(feeds, timeout=timeout)
        self.processor = ArticleProcessor()
        self.ranker = RankingService()
        self.summarizer = Summarizer(ollama_url, ollama_model)
        self.ideas = ContentIdeas()
        self.database = database
        self.brand_name = brand_name
        self.industry = industry
        self.lookback_days = lookback_days

    def generate(self, scheduled_key=None):
        raw_articles, statuses = self.rss.fetch_all()
        normalized = self.processor.normalize(raw_articles, self.lookback_days)
        ranked = self.ranker.rank(normalized)
        duplicates = self.processor.duplicates_removed
        selected = ranked[:5]

        bullets = []
        content_ideas = []
        for article in selected:
            ai_summary = self.summarizer.summarize_article(article)
            published = article["published_at"]
            bullets.append({
                "headline": article["title"],
                "summary": ai_summary,
                "category": article["category"],
                "source_name": article["source_name"],
                "published_at": published,
                "url": article["url"],
            })
            content_ideas.append(self.ideas.for_article(article, self.brand_name))

        now = datetime.now(timezone.utc)
        report = {
            "digest_date": now.date().isoformat(),
            "generated_at": now.isoformat(timespec="seconds"),
            "brand_name": self.brand_name,
            "industry": self.industry,
            "complete": len(bullets) == 5,
            "bullets": bullets,
            "content_ideas": content_ideas,
            "statistics": {
                "total_feeds": len(statuses),
                "successful_feeds": sum(1 for status in statuses if status["success"]),
                "total_articles": len(raw_articles),
                "duplicates_removed": max(0, duplicates),
                "selected_articles": len(selected),
            },
            "feed_status": statuses,
        }

        for article in ranked:
            article["collected_at"] = now.isoformat(timespec="seconds")
        self.database.save_articles(ranked)
        self.database.save_feed_status(statuses)
        saved, digest_id = self.database.save_digest(report, scheduled_key)
        report["id"] = digest_id
        report["saved"] = saved
        return report


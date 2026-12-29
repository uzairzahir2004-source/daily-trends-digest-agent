from services.article_processor import ArticleProcessor


def test_normalize_removes_duplicates_and_cleans_html():
    processor = ArticleProcessor()
    raw = [
        {"title": "  AI <b>Advances</b>  ", "url": "https://example.com/ai",
         "description": "<p>Machine <b>learning</b> advances.</p>",
         "source_name": "Example", "published": None, "published_struct": None},
        {"title": "AI Advances", "url": "https://example.com/ai-copy",
         "description": "Duplicate", "source_name": "Example",
         "published": None, "published_struct": None},
    ]
    articles = processor.normalize(raw, lookback_days=30)
    assert len(articles) == 1
    assert processor.duplicates_removed == 1
    assert "Machine learning advances." in articles[0]["description"]


def test_invalid_url_is_removed():
    processor = ArticleProcessor()
    raw = [{"title": "Valid title", "url": "javascript:alert(1)",
             "description": "", "source_name": "Test"}]
    assert processor.normalize(raw) == []


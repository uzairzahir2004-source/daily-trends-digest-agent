import requests
from services.rss_service import RSSService


class MockResponse:
    content = b"""<?xml version='1.0'?>
    <rss><channel><title>Test</title>
    <item><title>Test AI chip</title><link>https://example.com/story</link>
    <description>Test description</description><pubDate>Mon, 20 Jan 2025 12:00:00 GMT</pubDate></item>
    </channel></rss>"""
    def raise_for_status(self):
        return None


def test_fetch_all_handles_mock_feed(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: MockResponse())
    service = RSSService([{"name": "Test", "url": "https://example.com/rss"}])
    articles, statuses = service.fetch_all()
    assert len(articles) == 1
    assert articles[0]["title"] == "Test AI chip"
    assert statuses[0]["success"] is True


def test_fetch_all_handles_connection_error(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.ConnectionError("offline")
    monkeypatch.setattr(requests, "get", fail)
    service = RSSService([{"name": "Offline", "url": "https://example.com/rss"}])
    articles, statuses = service.fetch_all()
    assert articles == []
    assert statuses[0]["success"] is False


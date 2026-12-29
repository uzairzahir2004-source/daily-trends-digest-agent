from pathlib import Path
from app import create_app


def test_dashboard_routes_and_generate(tmp_path, monkeypatch):
    app = create_app({
        "TESTING": True,
        "DATABASE_PATH": str(tmp_path / "test.db"),
        "GENERATED_DIR": Path(tmp_path),
        "SECRET_KEY": "test",
    })
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/digest").status_code == 200
    assert client.get("/news").status_code == 200
    assert client.get("/ideas").status_code == 200
    assert client.get("/feed-status").status_code == 200
    assert client.get("/history").status_code == 200
    assert client.get("/settings").status_code == 200


def test_five_bullet_limit_and_source_links(monkeypatch, tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE_PATH": str(tmp_path / "digest.db"),
        "GENERATED_DIR": Path(tmp_path),
    })
    agent = app.config["NEWS_AGENT"]
    articles = []
    for index in range(8):
        articles.append({
            "title": f"AI technology story {index}",
            "description": "A technology development was reported.",
            "url": f"https://example.com/{index}",
            "source_name": "Example",
        })
    monkeypatch.setattr(agent.rss, "fetch_all", lambda: (
        articles,
        [{"name": "Example", "url": "https://example.com/rss", "success": True,
          "article_count": 8, "error": "", "checked_at": "2026-01-01T00:00:00Z"}],
    ))
    report = agent.generate("test-key")
    assert len(report["bullets"]) == 5
    assert all(item["url"].startswith("https://") for item in report["bullets"])
    assert len(report["content_ideas"]) == 5


from database.db import Database


def test_database_saves_and_prevents_duplicate_scheduled_digest(tmp_path):
    db = Database(tmp_path / "database.db")
    db.initialize()
    report = {
        "digest_date": "2026-01-01",
        "brand_name": "TechPulse AI",
        "industry": "Technology",
        "complete": False,
        "content_ideas": [],
        "bullets": [],
    }
    first, first_id = db.save_digest(report, "daily-2026-01-01")
    second, second_id = db.save_digest(report, "daily-2026-01-01")
    assert first is True
    assert second is False
    assert first_id == second_id
    assert db.get_digest(first_id)["digest_date"] == "2026-01-01"


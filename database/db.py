import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from database.models import SCHEMA


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Database:
    def __init__(self, path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)

    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def save_articles(self, articles):
        inserted = 0
        with self.connect() as connection:
            for article in articles:
                try:
                    cursor = connection.execute(
                        """INSERT OR IGNORE INTO articles
                        (title, description, url, source_name, published_at, category, score, collected_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        (
                            article["title"], article["description"], article["url"],
                            article["source_name"], article.get("published_at"),
                            article.get("category", "Technology"), article.get("score", 0),
                            article["collected_at"],
                        ),
                    )
                    inserted += cursor.rowcount
                except sqlite3.DatabaseError:
                    continue
        return inserted

    def save_feed_status(self, statuses):
        with self.connect() as connection:
            for status in statuses:
                connection.execute(
                    """INSERT INTO feed_status
                    (name, url, success, article_count, error, checked_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(name) DO UPDATE SET
                        url=excluded.url, success=excluded.success,
                        article_count=excluded.article_count, error=excluded.error,
                        checked_at=excluded.checked_at""",
                    (
                        status["name"], status["url"], int(status["success"]),
                        status["article_count"], status["error"], status["checked_at"],
                    ),
                )

    def save_digest(self, report, scheduled_key=None):
        with self.connect() as connection:
            if scheduled_key:
                existing = connection.execute(
                    "SELECT id FROM digests WHERE scheduled_key = ?", (scheduled_key,)
                ).fetchone()
                if existing:
                    return False, existing["id"]
            cursor = connection.execute(
                """INSERT INTO digests
                (digest_date, scheduled_key, brand_name, industry, complete, report_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    report["digest_date"], scheduled_key, report["brand_name"],
                    report["industry"], int(report["complete"]),
                    json.dumps(report, ensure_ascii=False), utc_now(),
                ),
            )
            return True, cursor.lastrowid

    def get_digests(self, limit=30):
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM digests ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [
            {"id": row["id"], "digest_date": row["digest_date"],
             "complete": bool(row["complete"]), "created_at": row["created_at"],
             "report": json.loads(row["report_json"])}
            for row in rows
        ]

    def get_digest(self, digest_id):
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM digests WHERE id = ?", (digest_id,)
            ).fetchone()
        if not row:
            return None
        report = json.loads(row["report_json"])
        report["id"] = row["id"]
        return report

    def get_feed_status(self):
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT * FROM feed_status ORDER BY name"
            ).fetchall()
        return [dict(row) for row in rows]

    def get_article_count(self):
        with self.connect() as connection:
            row = connection.execute("SELECT COUNT(*) AS count FROM articles").fetchone()
        return row["count"]

    def get_latest_update(self):
        with self.connect() as connection:
            row = connection.execute(
                "SELECT checked_at FROM feed_status WHERE success = 1 "
                "ORDER BY checked_at DESC LIMIT 1"
            ).fetchone()
        return row["checked_at"] if row else None


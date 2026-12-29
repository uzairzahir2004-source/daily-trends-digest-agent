SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    url TEXT NOT NULL UNIQUE,
    source_name TEXT NOT NULL,
    published_at TEXT,
    category TEXT NOT NULL DEFAULT 'Technology',
    score REAL NOT NULL DEFAULT 0,
    collected_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS digests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    digest_date TEXT NOT NULL,
    scheduled_key TEXT,
    brand_name TEXT NOT NULL,
    industry TEXT NOT NULL,
    complete INTEGER NOT NULL DEFAULT 1,
    report_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(scheduled_key)
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS feed_status (
    name TEXT PRIMARY KEY,
    url TEXT NOT NULL,
    success INTEGER NOT NULL DEFAULT 0,
    article_count INTEGER NOT NULL DEFAULT 0,
    error TEXT NOT NULL DEFAULT '',
    checked_at TEXT
);
"""


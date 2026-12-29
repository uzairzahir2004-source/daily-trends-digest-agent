import os
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

import config
from database.db import Database
from agents.news_agent import NewsAgent
from services.scheduler import DigestScheduler
from routes.dashboard import dashboard

load_dotenv()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "development-only-change-me"),
        BRAND_NAME=config.BRAND_NAME,
        INDUSTRY=config.INDUSTRY,
        DAILY_HOUR=config.DAILY_DIGEST_HOUR,
        DAILY_MINUTE=config.DAILY_DIGEST_MINUTE,
        GENERATED_DIR=Path(__file__).resolve().parent / "generated_digests",
        TESTING=False,
    )
    if test_config:
        app.config.update(test_config)

    database_path = app.config.get("DATABASE_PATH", config.DATABASE_PATH)
    database = Database(database_path)
    database.initialize()
    agent = NewsAgent(
        config.DEFAULT_FEEDS,
        database,
        app.config["BRAND_NAME"],
        app.config["INDUSTRY"],
        lookback_days=app.config.get("LOOKBACK_DAYS", config.LOOKBACK_DAYS),
        ollama_url=os.getenv("OLLAMA_URL", "http://127.0.0.1:11434"),
        ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2:3b"),
        timeout=12,
    )
    scheduler = DigestScheduler(config.TZ)
    scheduler.add_daily_job(
        lambda: agent.generate(
            f"daily-{datetime.now(timezone.utc).date().isoformat()}"
        ),
        app.config["DAILY_HOUR"],
        app.config["DAILY_MINUTE"],
    )
    if not app.config.get("TESTING"):
        scheduler.start()

    app.config["DATABASE"] = database
    app.config["NEWS_AGENT"] = agent
    app.config["SCHEDULER"] = scheduler
    app.register_blueprint(dashboard)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)


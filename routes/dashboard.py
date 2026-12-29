import json
from datetime import datetime, timezone
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, current_app, flash

dashboard = Blueprint("dashboard", __name__)


@dashboard.app_context_processor
def app_context():
    return {
        "brand_name": current_app.config["BRAND_NAME"],
        "industry": current_app.config["INDUSTRY"],
    }


@dashboard.route("/")
def index():
    db = current_app.config["DATABASE"]
    digests = db.get_digests(1)
    latest = digests[0] if digests else None
    return render_template(
        "index.html",
        latest=latest,
        feed_status=db.get_feed_status(),
        article_count=db.get_article_count(),
        latest_update=db.get_latest_update(),
    )


@dashboard.route("/generate", methods=["POST"])
def generate():
    agent = current_app.config["NEWS_AGENT"]
    scheduled_key = request.json.get("scheduled_key") if request.is_json else None
    report = agent.generate(scheduled_key)
    if report["saved"]:
        report_file = current_app.config["GENERATED_DIR"] / f"digest-{report['digest_date']}.json"
        report_file.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if request.is_json:
        return jsonify(report)
    flash("Digest generated successfully." if report["saved"] else "This scheduled digest was already generated.")
    return redirect(url_for("dashboard.digest"))


@dashboard.route("/news")
def news():
    db = current_app.config["DATABASE"]
    digests = db.get_digests(1)
    articles = digests[0]["report"]["bullets"] if digests else []
    return render_template("news.html", articles=articles)


@dashboard.route("/digest")
def digest():
    db = current_app.config["DATABASE"]
    digests = db.get_digests(1)
    report = digests[0]["report"] if digests else None
    return render_template("digest.html", report=report)


@dashboard.route("/ideas")
def ideas():
    db = current_app.config["DATABASE"]
    digests = db.get_digests(1)
    ideas = digests[0]["report"]["content_ideas"] if digests else []
    return render_template("ideas.html", ideas=ideas)


@dashboard.route("/feed-status")
def feed_status():
    db = current_app.config["DATABASE"]
    return render_template("feed_status.html", feeds=db.get_feed_status())


@dashboard.route("/history")
def history():
    digests = current_app.config["DATABASE"].get_digests()
    return render_template("history.html", digests=digests)


@dashboard.route("/history/<int:digest_id>")
def history_detail(digest_id):
    report = current_app.config["DATABASE"].get_digest(digest_id)
    if not report:
        return "Digest not found", 404
    return render_template("digest.html", report=report)


@dashboard.route("/settings", methods=["GET", "POST"])
def settings():
    if request.method == "POST":
        brand = request.form.get("brand_name", "").strip()
        industry = request.form.get("industry", "").strip()
        hour = request.form.get("daily_hour", "9")
        minute = request.form.get("daily_minute", "0")
        if brand:
            current_app.config["BRAND_NAME"] = brand
            current_app.config["NEWS_AGENT"].brand_name = brand
        if industry:
            current_app.config["INDUSTRY"] = industry
            current_app.config["NEWS_AGENT"].industry = industry
        try:
            hour_value = max(0, min(23, int(hour)))
            minute_value = max(0, min(59, int(minute)))
            scheduler = current_app.config["SCHEDULER"]
            scheduler.add_daily_job(
                lambda: current_app.config["NEWS_AGENT"].generate(
                    f"daily-{datetime.now(timezone.utc).date().isoformat()}"
                ),
                hour_value,
                minute_value,
            )
        except (ValueError, TypeError):
            flash("Invalid schedule time.")
            return redirect(url_for("dashboard.settings"))
        flash("Settings and schedule updated.")
        return redirect(url_for("dashboard.settings"))
    return render_template(
        "settings.html",
        hour=current_app.config["DAILY_HOUR"],
        minute=current_app.config["DAILY_MINUTE"],
    )


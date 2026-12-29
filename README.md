# Daily Trends Digest Agent

A complete Flask application that collects technology and AI news, removes duplicates, ranks important developments, produces exactly five source-linked digest bullets, and generates social media content ideas.

## Features

- Five configurable RSS feeds
- HTML cleaning, URL validation, date normalization, duplicate detection, and relevance ranking
- Exactly five strongest stories or an explicit incomplete-digest warning
- Source names, publication dates, and clickable original links
- Brand content ideas for LinkedIn, Instagram, or X
- SQLite article and digest history
- Manual digest generation and configurable APScheduler daily execution
- Responsive dark dashboard
- Optional Ollama integration with a rule-based fallback
- Mock-RSS pytest coverage

## Architecture

`app.py` creates the Flask application. The modular pipeline is:

`RSSService` -> `ArticleProcessor` -> `RankingService` -> `Summarizer` -> `ContentIdeas`

SQLite is managed by `database/db.py`, and Flask routes are in `routes/dashboard.py`.

## Installation on Windows 11

Open PowerShell in the project folder:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

Use the **GENERATE DAILY DIGEST** button on every page to run the real pipeline.

## Configuration

Copy `.env.example` to `.env` and adjust settings. Feed URLs are in `config.py`:

- TechCrunch: `https://techcrunch.com/feed/`
- The Verge: `https://www.theverge.com/rss/index.xml`
- Ars Technica: `https://feeds.arstechnica.com/arstechnica/index`
- MIT Technology Review: `https://www.technologyreview.com/feed/`
- WIRED: `https://www.wired.com/feed/rss`

The dashboard Settings page changes the brand name and industry for the running process. Scheduler changes can also be made there.

## Optional Ollama

Install Ollama and a model:

```powershell
ollama pull llama3.2:3b
```

Set `OLLAMA_URL` and `OLLAMA_MODEL` in `.env`. If Ollama is unavailable, the application automatically uses its factual rule-based fallback.

## Scheduler

APScheduler runs the local daily job while `python app.py` is running. Configure the hour and minute in Settings or `.env`. Automatic execution requires the application process to stay running. The same UTC date and daily scheduled key prevent accidental duplicate scheduled generation.

## Testing

```powershell
pytest -q
```

Tests use mock RSS and temporary SQLite databases. They do not require live internet access.

## Troubleshooting

- If a feed is unavailable, it is displayed in RSS Feed Status and processing continues.
- If fewer than five valid stories are available, the report is marked incomplete.
- If port 5000 is busy, stop the existing process or change the port in `app.py`.
- Ollama is optional; the rule-based summarizer remains fully functional.

## Project Structure

```text
app.py
config.py
requirements.txt
database/
agents/
services/
routes/
templates/
static/
tests/
generated_digests/
data/
```

## Screenshots

Screenshots can be placed in a `screenshots/` folder after running the application.

## GitHub Upload

```powershell
git init
git add .
git commit -m "Build Daily Trends Digest Agent"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/daily-trends-digest-agent.git
git push -u origin main
```

Suggested repository description:

`A Flask AI news digest agent that collects RSS feeds, ranks technology and AI trends, and generates five source-linked digest bullets and social media content ideas.`

## Future Improvements

- Feed management through the dashboard
- Persistent settings in SQLite
- Email or Slack delivery
- Richer language-model prompts
- Container deployment
- Article-level sentiment and entity analysis

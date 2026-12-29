import requests


class Summarizer:
    def __init__(self, ollama_url=None, model=None, timeout=20):
        self.ollama_url = ollama_url
        self.model = model
        self.timeout = timeout

    def summarize_article(self, article):
        if self.ollama_url and self.model:
            prompt = (
                "Summarize this verified news article for a technology audience. "
                "Use only the supplied text, write 1-2 concise factual sentences, "
                "and explain why it matters. Do not invent facts.\n\n"
                f"Headline: {article['title']}\n"
                f"Source text: {article.get('description', '')}"
            )
            try:
                response = requests.post(
                    f"{self.ollama_url}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False},
                    timeout=self.timeout,
                )
                response.raise_for_status()
                text = response.json().get("response", "").strip()
                if text:
                    return text
            except requests.RequestException:
                pass
        description = article.get("description", "").strip()
        if description:
            summary = " ".join(description.split(". ")[:2]).strip()
            if summary and not summary.endswith("."):
                summary += "."
        else:
            summary = "The headline provides the available reported detail."
        return f"{summary} This development is relevant to {article['category']}."


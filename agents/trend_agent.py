# agents/trend_agent.py
import os
import json
import re
import feedparser
from pytrends.request import TrendReq
from agents.base_llm import LLMRouter

REDDIT_FEEDS = [
    "https://www.reddit.com/r/ChatGPT/hot/.rss",
    "https://www.reddit.com/r/personalfinance/hot/.rss",
    "https://www.reddit.com/r/AItools/hot/.rss",
]

PROMPT_TEMPLATE = """You are a content strategist. Given these trending topics:
{signals}

Output ONLY valid JSON (no markdown, no explanation):
{{
  "topic": "one specific topic title",
  "keywords": ["kw1","kw2","kw3","kw4","kw5"],
  "search_volume": "high|medium|low",
  "youtube_angle": "clickbait-style YouTube title under 70 chars",
  "blog_angle": "SEO blog post title under 60 chars",
  "pod_ideas": ["product idea 1","product idea 2","product idea 3","product idea 4","product idea 5"]
}}"""

class TrendAgent:
    def __init__(self, content_dir: str = None):
        self.content_dir = content_dir or os.path.expanduser("~/income-machine/content")
        self.llm = LLMRouter()

    def run(self, date: str) -> dict:
        reddit = self._fetch_reddit_trends()
        google = self._fetch_google_trends()
        signals = "\n".join(reddit[:5] + google[:5])
        prompt = PROMPT_TEMPLATE.format(signals=signals)
        raw = self.llm.generate(prompt, mode="short")
        # Strip markdown code fences if present
        raw = re.sub(r'^```json?\s*', '', raw.strip())
        raw = re.sub(r'```\s*$', '', raw).strip()
        try:
            result = json.loads(raw)
        except json.JSONDecodeError as e:
            raise RuntimeError(f"TrendAgent: LLM returned invalid JSON: {e}\nRaw: {raw[:200]}")
        out_dir = os.path.join(self.content_dir, date)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "trend.json"), "w") as f:
            json.dump(result, f, indent=2)
        return result

    def _fetch_reddit_trends(self) -> list[str]:
        titles = []
        for url in REDDIT_FEEDS:
            try:
                feed = feedparser.parse(url)
                titles += [e.title for e in feed.entries[:5]]
            except Exception:
                pass
        return titles

    def _fetch_google_trends(self) -> list[str]:
        try:
            pt = TrendReq(hl="en-US", tz=360, timeout=(10, 25))
            pt.build_payload(["AI tools", "personal finance"], timeframe="now 1-d")
            related = pt.related_queries()
            results = []
            for key in related:
                df = related[key].get("top")
                if df is not None:
                    results += df["query"].tolist()[:3]
            return results
        except Exception:
            return ["AI tools 2026", "best free AI", "personal finance tips"]

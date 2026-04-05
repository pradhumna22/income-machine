# agents/newsletter_agent.py
import os
import json
from agents.base_llm import LLMRouter
from tools.beehiiv_client import BeehiivClient

DIGEST_PROMPT = """Write a weekly newsletter digest using these 5 blurbs:
{blurbs}

Rules:
- Start with a 1-sentence intro line (not "Welcome" — be interesting)
- Present each blurb as a section with a bold headline
- End with 1 affiliate CTA: "This week's tool pick: <a href='https://elevenlabs.io/?via=YOUR_REF'>ElevenLabs</a> — free AI voice generation"
- Output only HTML (no markdown). Keep it under 600 words total."""

class NewsletterAgent:
    def __init__(self, content_dir: str = None):
        self.content_dir = content_dir or os.path.expanduser("~/income-machine/content")
        self.llm = LLMRouter()
        self.beehiiv = BeehiivClient()

    def run(self, week_dates: list[str], scheduled_at: str | None = None) -> str:
        """Assembles weekly digest and sends via Beehiiv. Returns post ID."""
        blurbs = self._collect_blurbs(week_dates)
        top5 = blurbs[:5]
        blurbs_text = "\n\n".join(
            f"[{b['topic']}]: {b['blurb']}" for b in top5
        )
        content_html = self.llm.generate(
            DIGEST_PROMPT.format(blurbs=blurbs_text),
            mode="longform"
        )
        subject = f"This Week in AI & Finance — {week_dates[0]} to {week_dates[-1]}"
        return self.beehiiv.create_post(
            subject=subject,
            content_html=content_html,
            scheduled_at=scheduled_at
        )

    def _collect_blurbs(self, dates: list[str]) -> list[dict]:
        items = []
        for date in dates:
            blurb_path = os.path.join(self.content_dir, date, "newsletter_blurb.txt")
            trend_path = os.path.join(self.content_dir, date, "trend.json")
            if not os.path.exists(blurb_path):
                continue
            with open(blurb_path) as f:
                blurb = f.read().strip()
            topic = date
            if os.path.exists(trend_path):
                with open(trend_path) as f:
                    trend = json.load(f)
                topic = trend.get("topic", date)
            items.append({"topic": topic, "blurb": blurb})
        return items

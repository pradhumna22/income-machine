# agents/manager_agent.py
import os
import traceback
from datetime import date
from db.queue import TaskQueue
from agents.trend_agent import TrendAgent
from agents.content_agent import ContentAgent
from agents.youtube_agent import YouTubeAgent
from agents.blog_agent import BlogAgent
from agents.newsletter_agent import NewsletterAgent
from agents.design_agent import DesignAgent

CONTENT_DIR = os.path.expanduser("~/income-machine/content")

class ManagerAgent:
    def __init__(self):
        self.queue = TaskQueue()
        self.trend = TrendAgent(CONTENT_DIR)
        self.content = ContentAgent(CONTENT_DIR)
        self.youtube = YouTubeAgent(CONTENT_DIR)
        self.blog = BlogAgent(CONTENT_DIR)
        self.newsletter = NewsletterAgent(CONTENT_DIR)
        self.design = DesignAgent(CONTENT_DIR)

    def run_daily(self):
        today = date.today().isoformat()
        print(f"[Manager] Starting daily run for {today}")

        try:
            trend = self.trend.run(today)
            print(f"[Trend] Topic: {trend['topic']}")
        except Exception as e:
            print(f"[Trend] FAILED: {e}")
            return

        try:
            self.content.run(today, trend)
            print("[Content] article.md + script.txt + blurb.txt written")
        except Exception as e:
            print(f"[Content] FAILED: {e}")
            return

        for agent_name, run_fn in [
            ("YouTube", lambda: self.youtube.run(today, trend)),
            ("Blog", lambda: self.blog.run(today, trend)),
            ("Design", lambda: self.design.run(today, trend)),
        ]:
            try:
                result = run_fn()
                print(f"[{agent_name}] Success: {result}")
            except Exception as e:
                print(f"[{agent_name}] FAILED: {e}")
                traceback.print_exc()

        self._write_heartbeat(today)

    def run_weekly_newsletter(self, week_dates: list[str]):
        """Called every Sunday. Sends weekly digest."""
        try:
            post_id = self.newsletter.run(week_dates)
            print(f"[Newsletter] Sent: {post_id}")
        except Exception as e:
            print(f"[Newsletter] FAILED: {e}")

    def _write_heartbeat(self, date: str):
        path = os.path.expanduser("~/income-machine/.heartbeat")
        with open(path, "w") as f:
            f.write(date)

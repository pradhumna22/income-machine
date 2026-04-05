# tools/beehiiv_client.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()

class BeehiivClient:
    BASE = "https://api.beehiiv.com/v2"

    def __init__(self):
        self.api_key = os.getenv("BEEHIIV_API_KEY", "")
        self.publication_id = os.getenv("BEEHIIV_PUBLICATION_ID", "")

    def _headers(self):
        return {"Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"}

    def create_post(self, subject: str, content_html: str,
                    scheduled_at: str | None = None) -> str:
        """Creates and optionally schedules a newsletter. Returns post ID."""
        body = {
            "subject": subject,
            "content": {"html": content_html},
            "status": "confirmed" if not scheduled_at else "scheduled",
        }
        if scheduled_at:
            body["scheduled_at"] = scheduled_at
        resp = requests.post(
            f"{self.BASE}/publications/{self.publication_id}/posts",
            headers=self._headers(),
            json=body,
            timeout=30
        )
        resp.raise_for_status()
        return resp.json()["data"]["id"]

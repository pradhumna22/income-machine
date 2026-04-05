# tools/wordpress_client.py
import os
import requests
import markdown
from dotenv import load_dotenv

load_dotenv()

class WordPressClient:
    def __init__(self):
        self.base_url = os.getenv("WORDPRESS_URL", "").rstrip("/")
        user = os.getenv("WORDPRESS_USER", "admin")
        password = os.getenv("WORDPRESS_APP_PASSWORD", "")
        self.auth = (user, password)

    def create_post(self, title: str, content: str, slug: str,
                    meta_description: str = "") -> int:
        """Creates a published post. Returns post ID."""
        # Content may already be HTML (from blog_agent) or markdown — handle both
        import re
        html = content if bool(re.search(r'<[a-z][\s\S]*>', content)) else markdown.markdown(content, extensions=["extra"])
        resp = requests.post(
            f"{self.base_url}/wp-json/wp/v2/posts",
            auth=self.auth,
            json={
                "title": title,
                "content": html,
                "slug": slug,
                "status": "publish",
                "meta": {"_yoast_wpseo_metadesc": meta_description}
            },
            timeout=30
        )
        resp.raise_for_status()
        return resp.json()["id"]

    def list_posts(self, count: int = 20) -> list[dict]:
        """Returns recent posts [{id, slug, link}]."""
        resp = requests.get(
            f"{self.base_url}/wp-json/wp/v2/posts",
            auth=self.auth,
            params={"per_page": count, "_fields": "id,slug,link"},
            timeout=30
        )
        resp.raise_for_status()
        return resp.json()

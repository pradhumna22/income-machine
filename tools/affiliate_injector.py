# tools/affiliate_injector.py
import json
import os
import re

DEFAULT_LINKS = os.path.join(os.path.dirname(__file__), "..", "config", "affiliate_links.json")

class AffiliateInjector:
    def __init__(self, links_path: str = None):
        path = links_path or DEFAULT_LINKS
        if not os.path.exists(path):
            self.links = {}
            return
        with open(path) as f:
            self.links = json.load(f)

    def inject(self, html: str) -> str:
        """Replaces first occurrence of each keyword with affiliate link."""
        for keyword, url in self.links.items():
            # Skip if already linked
            if f'href="{url}"' in html:
                continue
            pattern = re.compile(rf'\b({re.escape(keyword)})\b', re.IGNORECASE)
            replacement = f'<a href="{url}" rel="nofollow" target="_blank">\\1</a>'
            html = pattern.sub(replacement, html, count=1)
        return html

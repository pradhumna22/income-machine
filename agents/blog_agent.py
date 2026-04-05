# agents/blog_agent.py
import os
import json
import re
from agents.base_llm import LLMRouter
from tools.affiliate_injector import AffiliateInjector
from tools.wordpress_client import WordPressClient

META_PROMPT = """Given this blog article title: {title}
Output ONLY valid JSON:
{{"meta_title": "SEO title max 60 chars", "meta_description": "SEO description max 155 chars", "slug": "url-slug-lowercase-dashes"}}"""

class BlogAgent:
    def __init__(self, content_dir: str = None):
        self.content_dir = content_dir or os.path.expanduser("~/income-machine/content")
        self.llm = LLMRouter()
        self.injector = AffiliateInjector()
        self.wp = WordPressClient()

    def run(self, date: str, trend: dict) -> int:
        """Returns WordPress post ID."""
        article_path = os.path.join(self.content_dir, date, "article.md")
        with open(article_path) as f:
            article_md = f.read()

        # Extract H1 title from markdown
        title_match = re.search(r'^#\s+(.+)', article_md, re.MULTILINE)
        title = title_match.group(1) if title_match else trend.get("blog_angle", trend["topic"])

        # Convert markdown first, then inject affiliate links into HTML
        import markdown as md_lib
        article_html = md_lib.markdown(article_md, extensions=["extra"])
        article_with_links = self.injector.inject(article_html)

        # Generate SEO metadata
        raw = self.llm.generate(META_PROMPT.format(title=title), mode="short")
        import re
        raw = re.sub(r'^```json?\s*', '', raw.strip())
        raw = re.sub(r'```\s*$', '', raw).strip()
        try:
            meta = json.loads(raw)
        except json.JSONDecodeError as e:
            raise RuntimeError(f"BlogAgent: LLM returned invalid JSON: {e}\nRaw: {raw[:200]}")

        # Publish
        return self.wp.create_post(
            title=title,
            content=article_with_links,
            slug=meta["slug"],
            meta_description=meta["meta_description"]
        )

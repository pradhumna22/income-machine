# tests/test_dry_run.py
"""
Dry-run test: runs the full pipeline with real LLM calls but mocked publishers.
Run this once after all API keys are set to verify everything works end-to-end.
Requires: Ollama running, .env populated with at least GEMINI_API_KEY.
"""
import pytest
pytestmark = pytest.mark.integration
import os, json
from unittest.mock import MagicMock, patch
from datetime import date

def test_full_pipeline_dry_run(tmp_path):
    today = date.today().isoformat()

    # Trend Agent — real call (uses Ollama)
    from agents.trend_agent import TrendAgent
    trend_agent = TrendAgent(content_dir=str(tmp_path))
    trend = trend_agent.run(today)
    assert "topic" in trend
    assert len(trend["keywords"]) > 0
    print(f"\n[Trend] {trend['topic']}")

    # Content Agent — real call (uses Gemini/Ollama)
    from agents.content_agent import ContentAgent
    content_agent = ContentAgent(content_dir=str(tmp_path))
    content_agent.run(today, trend)
    date_dir = tmp_path / today
    assert (date_dir / "article.md").exists()
    assert (date_dir / "script.txt").exists()
    assert (date_dir / "newsletter_blurb.txt").exists()
    print(f"[Content] Files written to {date_dir}")

    # Blog Agent — mock WordPress publish
    from agents.blog_agent import BlogAgent
    blog = BlogAgent(content_dir=str(tmp_path))
    blog.wp = MagicMock()
    blog.wp.create_post.return_value = 999
    blog.wp.list_posts.return_value = []
    post_id = blog.run(today, trend)
    assert post_id == 999
    print(f"[Blog] Mock post created: {post_id}")

    print("\nDry-run PASSED. Ready to go live.")

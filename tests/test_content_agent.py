import os, json
from unittest.mock import MagicMock
from agents.content_agent import ContentAgent

def test_run_creates_three_files(tmp_path):
    agent = ContentAgent(content_dir=str(tmp_path))
    agent.llm = MagicMock()
    agent.llm.generate.side_effect = [
        "# Best Free AI Tools\n\nContent here...",   # article
        "Hook line.\n\nPoint 1. Point 2. CTA.",        # script
        "AI tools are changing everything. Check out Jasper: https://aff.link"  # blurb
    ]
    trend = {
        "topic": "Best AI tools 2026",
        "keywords": ["ai tools"],
        "youtube_angle": "Top 5 Free AI Tools",
        "blog_angle": "Best Free AI Tools",
        "pod_ideas": []
    }
    agent.run("2026-04-04", trend)

    date_dir = tmp_path / "2026-04-04"
    assert (date_dir / "article.md").exists()
    assert (date_dir / "script.txt").exists()
    assert (date_dir / "newsletter_blurb.txt").exists()
    article = (date_dir / "article.md").read_text()
    assert "AI Tools" in article

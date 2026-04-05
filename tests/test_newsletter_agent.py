# tests/test_newsletter_agent.py
import os
from unittest.mock import MagicMock
from agents.newsletter_agent import NewsletterAgent

def test_run_sends_newsletter(tmp_path):
    agent = NewsletterAgent(content_dir=str(tmp_path))
    agent.llm = MagicMock()
    agent.llm.generate.return_value = "<h2>This Week</h2><p>Top 5 stories...</p>"
    agent.beehiiv = MagicMock()
    agent.beehiiv.create_post.return_value = "post_xyz"

    # Create 7 blurb files
    for i in range(7):
        date = f"2026-04-0{i+1}"
        d = tmp_path / date
        d.mkdir()
        (d / "newsletter_blurb.txt").write_text(f"Blurb {i+1} content here.")
        (d / "trend.json").write_text(f'{{"topic": "Topic {i+1}", "search_volume": "high", "keywords": []}}')

    result = agent.run(week_dates=[f"2026-04-0{i+1}" for i in range(7)])
    assert result == "post_xyz"
    agent.beehiiv.create_post.assert_called_once()

# tests/test_trend_agent.py
import pytest
from unittest.mock import patch, MagicMock
import json, os, sys
from agents.trend_agent import TrendAgent

def test_run_returns_valid_json(tmp_path):
    agent = TrendAgent(content_dir=str(tmp_path))
    mock_llm = MagicMock()
    mock_llm.generate.return_value = json.dumps({
        "topic": "Best AI tools 2026",
        "keywords": ["ai tools", "free ai", "chatgpt", "gemini", "llm"],
        "search_volume": "high",
        "youtube_angle": "Top 5 Free AI Tools You NEED in 2026",
        "blog_angle": "Best Free AI Tools for Productivity in 2026",
        "pod_ideas": [
            "AI Tools Addict mug",
            "I Run on AI t-shirt",
            "Prompt Engineer sticker",
            "Machine Learning is My Cardio hoodie",
            "ChatGPT Made Me Do It phone case"
        ]
    })
    agent.llm = mock_llm

    with patch.object(agent, '_fetch_reddit_trends', return_value=["AI tools trending"]):
        with patch.object(agent, '_fetch_google_trends', return_value=["free ai tools"]):
            result = agent.run("2026-04-04")

    assert result["topic"] == "Best AI tools 2026"
    assert len(result["keywords"]) == 5
    assert len(result["pod_ideas"]) == 5
    output_file = tmp_path / "2026-04-04" / "trend.json"
    assert output_file.exists()

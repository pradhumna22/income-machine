# tests/test_youtube_agent.py
from unittest.mock import MagicMock, patch
from agents.youtube_agent import YouTubeAgent
import os

def test_run_produces_video_id(tmp_path):
    agent = YouTubeAgent(content_dir=str(tmp_path))
    agent.tts = MagicMock()
    agent.tts.synthesize.return_value = str(tmp_path / "audio.mp3")
    agent.pexels = MagicMock()
    agent.pexels.fetch_clips.return_value = ["http://fake.mp4"]
    agent.pexels.download_clips.return_value = [str(tmp_path / "clip.mp4")]
    agent.assembler = MagicMock()
    agent.assembler.assemble.return_value = str(tmp_path / "final.mp4")
    agent.youtube = MagicMock()
    agent.youtube.upload.return_value = "vid_abc123"
    agent.llm = MagicMock()
    agent.llm.generate.return_value = '{"title":"Top AI Tools","description":"desc","tags":["ai"]}'

    date_dir = tmp_path / "2026-04-04"
    date_dir.mkdir()
    (date_dir / "script.txt").write_text("This is the script.")

    trend = {"topic": "AI tools", "youtube_angle": "Top AI Tools", "keywords": ["ai"]}
    result = agent.run("2026-04-04", trend)
    assert result == "vid_abc123"

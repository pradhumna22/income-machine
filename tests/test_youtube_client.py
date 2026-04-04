# tests/test_youtube_client.py
from unittest.mock import patch, MagicMock
from tools.youtube_client import YouTubeClient

def test_upload_returns_video_id():
    client = YouTubeClient.__new__(YouTubeClient)
    mock_service = MagicMock()
    mock_service.videos().insert().execute.return_value = {"id": "abc123"}
    client.service = mock_service

    with patch('tools.youtube_client.MediaFileUpload') as mock_media:
        mock_media.return_value = MagicMock()
        vid_id = client.upload(
            video_path="/tmp/video.mp4",
            title="Test Title",
            description="Test desc",
            tags=["ai", "tools"],
            scheduled_time=None
        )
    assert vid_id == "abc123"

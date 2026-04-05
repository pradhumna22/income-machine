# tests/test_beehiiv_client.py
from unittest.mock import patch, MagicMock
from tools.beehiiv_client import BeehiivClient

def test_create_post_returns_post_id():
    client = BeehiivClient.__new__(BeehiivClient)
    client.api_key = "fake_key"
    client.publication_id = "pub_test"
    with patch('tools.beehiiv_client.requests.post') as mock_post:
        mock_post.return_value.json.return_value = {"data": {"id": "post_abc"}}
        mock_post.return_value.raise_for_status = MagicMock()
        post_id = client.create_post(
            subject="Weekly AI Digest",
            content_html="<p>Hello</p>",
            scheduled_at=None
        )
    assert post_id == "post_abc"

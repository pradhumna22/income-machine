# tests/test_wordpress_client.py
from unittest.mock import patch, MagicMock
from tools.wordpress_client import WordPressClient

def test_create_post_returns_post_id():
    client = WordPressClient.__new__(WordPressClient)
    client.base_url = "http://test.com"
    client.auth = ("admin", "pass")
    with patch('tools.wordpress_client.requests.post') as mock_post:
        mock_post.return_value.json.return_value = {"id": 42}
        mock_post.return_value.raise_for_status = MagicMock()
        post_id = client.create_post(
            title="Test Title",
            content="<p>Content</p>",
            slug="test-title",
            meta_description="Meta desc"
        )
    assert post_id == 42

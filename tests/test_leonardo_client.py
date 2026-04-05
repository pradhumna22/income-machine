from unittest.mock import patch, MagicMock
from tools.leonardo_client import LeonardoClient

def test_generate_returns_image_urls():
    client = LeonardoClient.__new__(LeonardoClient)
    client.api_key = "fake"
    with patch('tools.leonardo_client.requests.post') as mock_post:
        with patch('tools.leonardo_client.requests.get') as mock_get:
            mock_post.return_value.json.return_value = {
                "sdGenerationJob": {"generationId": "gen_123"}
            }
            mock_post.return_value.raise_for_status = MagicMock()
            mock_get.return_value.json.return_value = {
                "generations_by_pk": {
                    "generated_images": [{"url": "https://cdn.leonardo.ai/img1.png"}],
                    "status": "COMPLETE"
                }
            }
            mock_get.return_value.raise_for_status = MagicMock()
            urls = client.generate("A cute corgi with sunglasses", num_images=1)
    assert urls == ["https://cdn.leonardo.ai/img1.png"]

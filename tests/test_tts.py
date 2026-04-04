# tests/test_tts.py
import pytest
from unittest.mock import patch, MagicMock
from tools.tts import TTSRouter

def test_uses_elevenlabs_when_available(tmp_path):
    router = TTSRouter(api_key="fake_key")
    out_path = str(tmp_path / "audio.mp3")
    with patch.object(router, '_elevenlabs_tts', return_value=True) as mock:
        result = router.synthesize("Hello world", out_path)
    mock.assert_called_once_with("Hello world", out_path)
    assert result == out_path

def test_falls_back_to_coqui_when_elevenlabs_fails(tmp_path):
    router = TTSRouter(api_key="fake_key")
    out_path = str(tmp_path / "audio.mp3")
    with patch.object(router, '_elevenlabs_tts', side_effect=Exception("quota")):
        with patch.object(router, '_coqui_tts', return_value=True) as mock:
            result = router.synthesize("Hello world", out_path)
    mock.assert_called_once()
    assert result == out_path

def test_uses_coqui_when_no_api_key(tmp_path):
    router = TTSRouter(api_key="")
    out_path = str(tmp_path / "audio.mp3")
    with patch.object(router, '_coqui_tts', return_value=True) as mock:
        result = router.synthesize("Hello", out_path)
    mock.assert_called_once()

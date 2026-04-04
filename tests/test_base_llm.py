# tests/test_base_llm.py
import pytest
from unittest.mock import patch, MagicMock
from agents.base_llm import LLMRouter


def test_uses_gemini_for_longform():
    router = LLMRouter()
    # Ensure Gemini path is taken regardless of env
    with patch('agents.base_llm.GEMINI_API_KEY', 'fake_key'):
        with patch.object(router, '_call_gemini', return_value='article text') as mock:
            result = router.generate("Write an article", mode="longform")
    mock.assert_called_once()
    assert result == 'article text'


def test_uses_ollama_for_short():
    router = LLMRouter()
    with patch.object(router, '_call_ollama', return_value='{"title":"test"}') as mock:
        result = router.generate("Write a title", mode="short")
    mock.assert_called_once()
    assert result == '{"title":"test"}'


def test_falls_back_to_ollama_when_gemini_fails():
    router = LLMRouter()
    with patch('agents.base_llm.GEMINI_API_KEY', 'fake_key'):
        with patch.object(router, '_call_gemini', side_effect=Exception("quota")):
            with patch.object(router, '_call_ollama', return_value='fallback') as mock:
                result = router.generate("Write an article", mode="longform")
    mock.assert_called_once()
    assert result == 'fallback'

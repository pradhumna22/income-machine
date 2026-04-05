# agents/base_llm.py
import os
import ollama
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
OLLAMA_FALLBACK = os.getenv("OLLAMA_FALLBACK_MODEL", "llama3.2:3b")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

class LLMRouter:
    """Routes LLM calls: longform → Gemini Flash (free); short → Ollama always."""

    def generate(self, prompt: str, mode: str = "short") -> str:
        """
        mode='short'    → Ollama (metadata, titles, tags, routing)
        mode='longform' → Gemini Flash first, Ollama fallback
        """
        if mode == "longform" and GEMINI_API_KEY:
            try:
                return self._call_gemini(prompt)
            except Exception:
                return self._call_ollama(prompt)
        return self._call_ollama(prompt)

    def _call_gemini(self, prompt: str) -> str:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()

    def _call_ollama(self, prompt: str) -> str:
        try:
            response = ollama.generate(model=OLLAMA_MODEL, prompt=prompt)
            return response["response"].strip()
        except Exception as primary_err:
            try:
                response = ollama.generate(model=OLLAMA_FALLBACK, prompt=prompt)
                return response["response"].strip()
            except Exception as fallback_err:
                raise RuntimeError(
                    f"Both Ollama models failed. Primary ({OLLAMA_MODEL}): {primary_err}. "
                    f"Fallback ({OLLAMA_FALLBACK}): {fallback_err}"
                ) from fallback_err

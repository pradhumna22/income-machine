# tools/tts.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()

ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")

class TTSRouter:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY", "")

    def synthesize(self, text: str, output_path: str) -> str:
        """Returns output_path after writing MP3."""
        if self.api_key:
            try:
                self._elevenlabs_tts(text, output_path)
                return output_path
            except Exception:
                pass
        self._coqui_tts(text, output_path)
        return output_path

    def _elevenlabs_tts(self, text: str, output_path: str):
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
        headers = {"xi-api-key": self.api_key, "Content-Type": "application/json"}
        body = {
            "text": text[:2500],  # Stay under monthly limit
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}
        }
        resp = requests.post(url, json=body, headers=headers, timeout=60)
        resp.raise_for_status()
        with open(output_path, "wb") as f:
            f.write(resp.content)

    def _coqui_tts(self, text: str, output_path: str):
        from TTS.api import TTS
        tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False)
        tts.tts_to_file(text=text[:5000], file_path=output_path)

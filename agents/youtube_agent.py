# agents/youtube_agent.py
import os
import json
from agents.base_llm import LLMRouter
from tools.tts import TTSRouter
from tools.pexels_client import PexelsClient
from tools.video_assembler import VideoAssembler
from tools.youtube_client import YouTubeClient

META_PROMPT = """Given this YouTube video topic: {topic}
Output ONLY valid JSON:
{{"title": "title under 100 chars", "description": "description 200 chars with {keywords} keywords", "tags": ["tag1","tag2","tag3","tag4","tag5"]}}"""

class YouTubeAgent:
    def __init__(self, content_dir: str = None):
        self.content_dir = content_dir or os.path.expanduser("~/income-machine/content")
        self.llm = LLMRouter()
        self.tts = TTSRouter()
        self.pexels = PexelsClient()
        self.assembler = VideoAssembler()
        try:
            self.youtube = YouTubeClient()
        except Exception as e:
            self.youtube = None
            self._youtube_init_error = str(e)

    def run(self, date: str, trend: dict) -> str:
        """Returns YouTube video ID."""
        out_dir = os.path.join(self.content_dir, date)
        script_path = os.path.join(out_dir, "script.txt")
        with open(script_path) as f:
            script = f.read()

        # TTS
        audio_path = os.path.join(out_dir, "voiceover.mp3")
        self.tts.synthesize(script, audio_path)

        # Stock clips
        clip_urls = self.pexels.fetch_clips(trend["topic"], count=5)
        clip_paths = self.pexels.download_clips(clip_urls, out_dir)

        # Assemble video
        video_path = os.path.join(out_dir, "final.mp4")
        self.assembler.assemble(audio_path, clip_paths, video_path, trend["topic"])

        # Generate metadata
        raw = self.llm.generate(
            META_PROMPT.format(topic=trend["topic"],
                               keywords=", ".join(trend.get("keywords", []))),
            mode="short"
        )
        import re
        raw = re.sub(r'^```json?\s*', '', raw.strip())
        raw = re.sub(r'```\s*$', '', raw).strip()
        try:
            meta = json.loads(raw)
        except json.JSONDecodeError as e:
            raise RuntimeError(f"YouTubeAgent: LLM returned invalid JSON: {e}\nRaw: {raw[:200]}")

        # Upload
        if self.youtube is None:
            raise RuntimeError(
                f"YouTubeClient not initialised (missing/expired OAuth credentials): "
                f"{getattr(self, '_youtube_init_error', 'unknown error')}"
            )
        return self.youtube.upload(
            video_path=video_path,
            title=meta["title"],
            description=meta["description"],
            tags=meta["tags"]
        )

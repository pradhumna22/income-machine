# tools/pexels_client.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()

class PexelsClient:
    BASE = "https://api.pexels.com/videos"

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("PEXELS_API_KEY", "")

    def fetch_clips(self, query: str, count: int = 5) -> list[str]:
        """Returns list of video file URLs (SD quality, royalty-free)."""
        headers = {"Authorization": self.api_key}
        resp = requests.get(
            f"{self.BASE}/search",
            params={"query": query, "per_page": count, "size": "medium"},
            headers=headers, timeout=30
        )
        resp.raise_for_status()
        videos = resp.json().get("videos", [])
        urls = []
        for v in videos:
            files = v.get("video_files", [])
            sd = next((f["link"] for f in files if f.get("quality") == "sd"), None)
            if sd:
                urls.append(sd)
        return urls[:count]

    def download_clips(self, urls: list[str], out_dir: str) -> list[str]:
        paths = []
        for i, url in enumerate(urls):
            path = os.path.join(out_dir, f"clip_{i}.mp4")
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            with open(path, "wb") as f:
                f.write(resp.content)
            paths.append(path)
        return paths

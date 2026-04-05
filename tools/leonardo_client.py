# tools/leonardo_client.py
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

class LeonardoClient:
    BASE = "https://cloud.leonardo.ai/api/rest/v1"

    def __init__(self):
        self.api_key = os.getenv("LEONARDO_API_KEY", "")

    def _headers(self):
        return {"Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"}

    def generate(self, prompt: str, num_images: int = 1) -> list[str]:
        """Generates images, returns list of CDN URLs."""
        resp = requests.post(
            f"{self.BASE}/generations",
            headers=self._headers(),
            json={
                "prompt": prompt,
                "num_images": num_images,
                "width": 1024,
                "height": 1024,
                "modelId": "b24e16ff-06e3-43eb-8d33-4416c2d75876"
            },
            timeout=30
        )
        resp.raise_for_status()
        gen_id = resp.json()["sdGenerationJob"]["generationId"]
        return self._poll(gen_id)

    def _poll(self, gen_id: str, max_wait: int = 60) -> list[str]:
        for _ in range(max_wait // 3):
            time.sleep(3)
            resp = requests.get(
                f"{self.BASE}/generations/{gen_id}",
                headers=self._headers(), timeout=30
            )
            resp.raise_for_status()
            data = resp.json().get("generations_by_pk", {})
            if data.get("status") == "COMPLETE":
                return [img["url"] for img in data.get("generated_images", [])]
        raise TimeoutError(f"Leonardo generation {gen_id} timed out")

    def download(self, url: str, out_path: str):
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
        with open(out_path, "wb") as f:
            f.write(resp.content)

    def generate_placeholder(self, text: str, out_path: str):
        """Generates a simple placeholder image when Leonardo credits are exhausted."""
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (1024, 1024), color=(30, 30, 60))
        draw = ImageDraw.Draw(img)
        # Wrap text
        words = text[:80].split()
        lines, line = [], []
        for w in words:
            if len(" ".join(line + [w])) < 30:
                line.append(w)
            else:
                lines.append(" ".join(line))
                line = [w]
        if line:
            lines.append(" ".join(line))
        y = 450
        for ln in lines:
            draw.text((512, y), ln, fill="white", anchor="mm")
            y += 60
        img.save(out_path)

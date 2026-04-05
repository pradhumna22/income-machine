# agents/design_agent.py
import os
import json
from agents.base_llm import LLMRouter
from tools.leonardo_client import LeonardoClient
from tools.pod_uploader import PODUploader

PROMPT_TEMPLATE = """Convert this product idea into a Leonardo AI image generation prompt:
Idea: {idea}
Rules: Be specific about colors, style (flat design, minimalist, retro), and subject.
Output ONLY the prompt string, no labels."""

META_PROMPT = """For a print-on-demand product called "{idea}", output ONLY valid JSON:
{{"title": "product title max 60 chars", "description": "product description 100 chars", "tags": ["tag1","tag2","tag3","tag4","tag5","tag6","tag7","tag8","tag9","tag10","tag11","tag12","tag13"]}}"""

class DesignAgent:
    def __init__(self, content_dir: str = None):
        self.content_dir = content_dir or os.path.expanduser("~/income-machine/content")
        self.llm = LLMRouter()
        self.leonardo = LeonardoClient()
        self.uploader = PODUploader()

    def run(self, date: str, trend: dict) -> int:
        """Returns count of successfully uploaded designs."""
        pod_ideas = trend.get("pod_ideas", [])[:5]
        out_dir = os.path.join(self.content_dir, date, "designs")
        os.makedirs(out_dir, exist_ok=True)
        uploaded = 0

        for idea in pod_ideas:
            try:
                img_prompt = self.llm.generate(
                    PROMPT_TEMPLATE.format(idea=idea), mode="short")
                try:
                    urls = self.leonardo.generate(img_prompt, num_images=1)
                    if not urls:
                        continue
                    img_path = os.path.join(out_dir, f"{idea[:20].replace(' ','_')}.png")
                    self.leonardo.download(urls[0], img_path)
                except Exception as e:
                    print(f"Leonardo failed for '{idea}': {e} — using placeholder")
                    img_path = os.path.join(out_dir, f"{idea[:20].replace(' ','_')}.png")
                    self.leonardo.generate_placeholder(idea, img_path)
                raw = self.llm.generate(META_PROMPT.format(idea=idea), mode="short")
                import re
                raw = re.sub(r'^```json?\s*', '', raw.strip())
                raw = re.sub(r'```\s*$', '', raw).strip()
                try:
                    meta = json.loads(raw)
                except json.JSONDecodeError as e:
                    print(f"DesignAgent: invalid JSON for '{idea}', skipping. Raw: {raw[:100]}")
                    continue
                rb = self.uploader.upload_redbubble(
                    img_path, meta["title"], meta["description"], meta["tags"])
                tp = self.uploader.upload_teepublic(
                    img_path, meta["title"], meta["tags"])
                if rb or tp:
                    uploaded += 1
            except Exception as e:
                print(f"Design agent error for '{idea}': {e}")
        self.uploader.close()
        return uploaded

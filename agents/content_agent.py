import os
from agents.base_llm import LLMRouter

ARTICLE_PROMPT = """Write a 1500-word SEO blog article about: {topic}
Target keywords: {keywords}
Title: {blog_angle}
Rules: Use H2/H3 headings, include numbered lists, add a conclusion with CTA.
Output ONLY the article in markdown. No preamble."""

SCRIPT_PROMPT = """Write an 800-word YouTube script about: {topic}
Title: {youtube_angle}
Rules: Start with a hook (first 15 seconds grabs attention), use short punchy sentences,
end with subscribe CTA. Output ONLY the script text. No timestamps or stage directions."""

BLURB_PROMPT = """Write a 3-sentence newsletter blurb about: {topic}
Sentence 1: surprising fact or hook.
Sentence 2: key insight.
Sentence 3: CTA linking to the blog post.
Output ONLY the 3 sentences. No labels."""

class ContentAgent:
    def __init__(self, content_dir: str = None):
        self.content_dir = content_dir or os.path.expanduser("~/income-machine/content")
        self.llm = LLMRouter()

    def run(self, date: str, trend: dict):
        topic = trend["topic"]
        keywords = ", ".join(trend.get("keywords", []))
        out_dir = os.path.join(self.content_dir, date)
        os.makedirs(out_dir, exist_ok=True)

        article = self.llm.generate(
            ARTICLE_PROMPT.format(topic=topic, keywords=keywords,
                                  blog_angle=trend.get("blog_angle", topic)),
            mode="longform"
        )
        script = self.llm.generate(
            SCRIPT_PROMPT.format(topic=topic, youtube_angle=trend.get("youtube_angle", topic)),
            mode="longform"
        )
        blurb = self.llm.generate(
            BLURB_PROMPT.format(topic=topic),
            mode="short"
        )

        with open(os.path.join(out_dir, "article.md"), "w") as f:
            f.write(article)
        with open(os.path.join(out_dir, "script.txt"), "w") as f:
            f.write(script)
        with open(os.path.join(out_dir, "newsletter_blurb.txt"), "w") as f:
            f.write(blurb)

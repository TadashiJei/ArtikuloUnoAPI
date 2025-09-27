from typing import List
import google.generativeai as genai


class GeminiProvider:
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def generate(self, prompt: str) -> str:
        resp = self.model.generate_content(prompt)
        return resp.text or ""

    def stream_generate(self, prompt: str):
        try:
            stream = self.model.generate_content(prompt, stream=True)
        except TypeError:
            # Fallback: no streaming support in this version
            yield self.generate(prompt)
            return
        for chunk in stream:
            text = getattr(chunk, "text", None) or getattr(chunk, "candidates", None)
            if hasattr(chunk, "text") and chunk.text:
                yield chunk.text

from typing import List
import httpx


class PerplexityProvider:
    def __init__(self, api_key: str, model: str = "llama-3.1-sonar-small-128k-online"):
        if not api_key:
            raise ValueError("PERPLEXITY_API_KEY is required")
        self.api_key = api_key
        self.model = model
        self.url = "https://api.perplexity.ai/chat/completions"

    def generate(self, prompt: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a helpful legal assistant. Provide concise, well-cited answers."},
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 1024,
        }
        with httpx.Client(timeout=60) as client:
            resp = client.post(self.url, headers=headers, json=data)
            resp.raise_for_status()
            j = resp.json()
            return j.get("choices", [{}])[0].get("message", {}).get("content", "")

    def stream_generate(self, prompt: str):
        # Perplexity streaming is not implemented here; yield the whole answer once
        yield self.generate(prompt)

from typing import List, Dict
import httpx


class GoogleCSE:
    def __init__(self, api_key: str, cx: str):
        if not api_key or not cx:
            raise ValueError("GOOGLE_CSE_API_KEY and GOOGLE_CSE_CX are required")
        self.api_key = api_key
        self.cx = cx

    def search(self, query: str, num: int = 3) -> List[Dict]:
        params = {
            "key": self.api_key,
            "cx": self.cx,
            "q": query,
            "num": max(1, min(10, num)),
        }
        url = "https://www.googleapis.com/customsearch/v1"
        with httpx.Client(timeout=30) as client:
            r = client.get(url, params=params)
            r.raise_for_status()
            j = r.json()
            items = j.get("items", [])
            return [
                {
                    "title": it.get("title"),
                    "url": it.get("link"),
                    "snippet": it.get("snippet"),
                }
                for it in items
            ]

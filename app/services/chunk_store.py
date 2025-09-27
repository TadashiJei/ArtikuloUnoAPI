import json
import os
from pathlib import Path
from typing import Dict, Optional


class ChunkStore:
    """
    Minimal JSONL-backed chunk store mapping chunk_id -> {text, doc_id, url}
    """

    def __init__(self, jsonl_path: str):
        self.jsonl_path = jsonl_path
        self._by_id: Dict[str, Dict] = {}

    def load(self):
        if not os.path.exists(self.jsonl_path):
            return self
        self._by_id.clear()
        with open(self.jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                cid = obj.get("chunk_id")
                if cid:
                    self._by_id[cid] = obj
        return self

    def get_text(self, chunk_id: str) -> Optional[str]:
        rec = self._by_id.get(chunk_id)
        return rec.get("text") if rec else None

    def get_doc_id(self, chunk_id: str) -> Optional[str]:
        rec = self._by_id.get(chunk_id)
        return rec.get("doc_id") if rec else None

    def get_url(self, chunk_id: str) -> Optional[str]:
        rec = self._by_id.get(chunk_id)
        return rec.get("url") if rec else None

    def get_title(self, chunk_id: str) -> Optional[str]:
        rec = self._by_id.get(chunk_id)
        return rec.get("title") if rec else None

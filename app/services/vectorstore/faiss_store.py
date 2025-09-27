import os
from pathlib import Path
from typing import List, Tuple

import faiss
import numpy as np


class FaissStore:
    def __init__(self, dim: int, index_path: str):
        self.dim = dim
        self.index_path = index_path
        self.index = faiss.IndexFlatIP(dim)
        self.ids: List[str] = []

    def add(self, embeddings: np.ndarray, ids: List[str]):
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)
        self.ids.extend(ids)

    def search(self, query_embeddings: np.ndarray, k: int) -> Tuple[np.ndarray, List[List[str]]]:
        faiss.normalize_L2(query_embeddings)
        scores, idx = self.index.search(query_embeddings, k)
        id_lists = []
        for row in idx:
            id_lists.append([self.ids[i] if 0 <= i < len(self.ids) else None for i in row])
        return scores, id_lists

    def save(self):
        Path(os.path.dirname(self.index_path)).mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, self.index_path)
        with open(self.index_path + ".ids", "w", encoding="utf-8") as f:
            for _id in self.ids:
                f.write(_id + "\n")

    def load(self):
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
            # update dim from loaded index
            try:
                self.dim = self.index.d
            except Exception:
                pass
            ids_file = self.index_path + ".ids"
            if os.path.exists(ids_file):
                with open(ids_file, "r", encoding="utf-8") as f:
                    self.ids = [line.strip() for line in f.readlines()]
        return self

    def count(self) -> int:
        try:
            return int(self.index.ntotal)
        except Exception:
            return 0

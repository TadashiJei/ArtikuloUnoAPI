from functools import lru_cache
from typing import List, Any


class EmbeddingService:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model: Any = None

    @property
    def model(self):
        if self._model is None:
            # Lazy import to avoid heavy deps at module import time
            from sentence_transformers import SentenceTransformer  # type: ignore

            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed(self, texts: List[str]):
        return self.model.encode(
            texts,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )


@lru_cache(maxsize=1)
def get_embedding_service(model_name: str) -> EmbeddingService:
    return EmbeddingService(model_name)

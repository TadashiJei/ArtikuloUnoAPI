from typing import List, Tuple
import numpy as np

from app.core.config import settings
from app.services.embeddings import get_embedding_service
from app.services.vectorstore.faiss_store import FaissStore
from app.services.chunk_store import ChunkStore


class RAGService:
    def __init__(self):
        self.embedder = get_embedding_service(settings.EMBEDDING_MODEL)
        if getattr(settings, "VECTOR_BACKEND", "faiss").lower() == "pgvector":
            # Placeholder for future pgvector integration
            # from app.services.vectorstore.pgvector_store import PgVectorStore
            # self.store = PgVectorStore(...)
            raise RuntimeError("pgvector backend not implemented yet")
        else:
            self.store = FaissStore(dim=384, index_path=settings.FAISS_INDEX_PATH).load()
        self.chunks = ChunkStore(settings.CHUNK_MAP_PATH).load()

    def retrieve(self, question: str, k: int = 5) -> Tuple[List[str], List[float], List[str], List[str], List[str], List[str]]:
        vec = self.embedder.embed([question])
        q = vec.astype(np.float32) if isinstance(vec, np.ndarray) else np.asarray(vec, dtype=np.float32)
        scores, id_lists = self.store.search(q, max(1, k))
        ids = id_lists[0] if id_lists else []
        scs = scores[0].tolist() if isinstance(scores, np.ndarray) and scores.size else []
        texts, urls, doc_ids, titles = [], [], [], []
        for idx, cid in enumerate(ids):
            if not cid:
                continue
            texts.append(self.chunks.get_text(cid) or "")
            urls.append(self.chunks.get_url(cid) or "")
            doc_ids.append(self.chunks.get_doc_id(cid) or None)
            titles.append(self.chunks.get_title(cid) or None)
        return texts, scs[: len(texts)], urls, doc_ids, titles, ids

    @staticmethod
    def build_prompt(question: str, corpus_chunks: List[str], web_snippets: List[str]) -> str:
        parts = [
            "You are a Philippine legal research assistant. Answer the question using the provided sources.",
            "Cite sources inline as [n] referencing the Sources list at the end. Prefer corpus sources.",
            "Be accurate and concise.",
            "",
            f"Question: {question}",
        ]
        if corpus_chunks:
            parts.append("\nCorpus Context:\n" + "\n\n---\n\n".join(corpus_chunks[:10]))
        if web_snippets:
            parts.append("\nWeb Findings:\n" + "\n\n---\n\n".join(web_snippets[:10]))
        parts.append("\nProvide the final answer first, followed by a bullet list of Sources with [n] labels.")
        return "\n".join(parts)

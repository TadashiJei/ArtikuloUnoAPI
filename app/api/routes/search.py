from fastapi import APIRouter, HTTPException
import numpy as np

from app.core.config import settings
from app.models.schemas import Chunk, SearchRequest, SearchResponse
from app.services.embeddings import get_embedding_service
from app.services.vectorstore.faiss_store import FaissStore
from app.services.chunk_store import ChunkStore


router = APIRouter(prefix="/search", tags=["search"])

_embedder = None
_store = None
_chunks = None


def _init_resources():
    global _embedder, _store, _chunks
    if _embedder is None:
        _embedder = get_embedding_service(settings.EMBEDDING_MODEL)
    if _store is None:
        # Initialize with a common default dim; real dim will be set on load
        _store = FaissStore(dim=384, index_path=settings.FAISS_INDEX_PATH).load()
    if _chunks is None:
        _chunks = ChunkStore(settings.CHUNK_MAP_PATH).load()


@router.post("", response_model=SearchResponse)
def search(req: SearchRequest):
    _init_resources()

    if _store.count() == 0:
        raise HTTPException(status_code=503, detail="Vector index not built yet. Run scripts/build_index.py first.")

    query_vec = _embedder.embed([req.query])
    if isinstance(query_vec, np.ndarray):
        q = query_vec.astype(np.float32)
    else:
        q = np.asarray(query_vec, dtype=np.float32)

    scores, id_lists = _store.search(q, max(1, req.top_k))
    ids = id_lists[0] if id_lists else []
    scs = scores[0].tolist() if isinstance(scores, np.ndarray) and scores.size else []

    results = []
    for rank, cid in enumerate(ids):
        if not cid:
            continue
        text = _chunks.get_text(cid) or ""
        doc_id = _chunks.get_doc_id(cid)
        score = float(scs[rank]) if rank < len(scs) else None
        results.append(Chunk(doc_id=doc_id, score=score, text=text))

    return SearchResponse(query=req.query, results=results)

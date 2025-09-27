import glob
import json
import os
import sys
from pathlib import Path

import numpy as np

# Ensure project root is on sys.path when running as a script
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.config import settings  # noqa: E402
from app.services.embeddings import get_embedding_service  # noqa: E402
from app.services.vectorstore.faiss_store import FaissStore  # noqa: E402
from app.utils.text import chunk_text  # noqa: E402


RAW_DIR = Path(settings.DATA_DIR) / "raw"
INDEX_PATH = settings.FAISS_INDEX_PATH
CHUNK_MAP = Path(settings.CHUNK_MAP_PATH)


def main():
    files = sorted(glob.glob(str(RAW_DIR / "*.json")))
    if not files:
        print("No raw files found in", RAW_DIR)
        return

    embedder = get_embedding_service(settings.EMBEDDING_MODEL)

    texts = []
    ids = []
    chunk_records = []

    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            obj = json.load(f)
        doc_id = obj.get("id") or Path(fp).stem
        url = obj.get("url")
        title = obj.get("title")
        chunks = chunk_text(obj.get("text", ""))
        for j, ch in enumerate(chunks):
            texts.append(ch)
            cid = f"{doc_id}::chunk_{j}"
            ids.append(cid)
            chunk_records.append({
                "chunk_id": cid,
                "doc_id": doc_id,
                "url": url,
                "title": title,
                "text": ch,
            })

    print("Embedding", len(texts), "chunks...")
    embs = embedder.embed(texts)
    dim = int(embs.shape[1])

    # Ensure index directory exists
    Path(os.path.dirname(INDEX_PATH)).mkdir(parents=True, exist_ok=True)

    store = FaissStore(dim=dim, index_path=INDEX_PATH)
    store.add(embs.astype(np.float32), ids)
    store.save()
    print("Saved index to", INDEX_PATH)

    # Write chunk mapping JSONL
    CHUNK_MAP.parent.mkdir(parents=True, exist_ok=True)
    with open(CHUNK_MAP, "w", encoding="utf-8") as f:
        for rec in chunk_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("Wrote chunk map to", CHUNK_MAP)


if __name__ == "__main__":
    main()

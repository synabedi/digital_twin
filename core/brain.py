import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from core.settings import STORE_PATH, TOP_K


class _VectorStore:
    def __init__(self, path: str):
        self._dir      = Path(path)
        self._dir.mkdir(parents=True, exist_ok=True)
        self._doc_file = self._dir / "docs.json"
        self._emb_file = self._dir / "embeddings.npy"
        self._docs: list[dict]         = []
        self._embs: np.ndarray | None  = None
        self._load()

    def _load(self):
        if self._doc_file.exists():
            self._docs = json.loads(self._doc_file.read_text())
        if self._emb_file.exists() and self._docs:
            self._embs = np.load(str(self._emb_file))

    def _save(self):
        self._doc_file.write_text(json.dumps(self._docs))
        if self._embs is not None:
            np.save(str(self._emb_file), self._embs)

    def count(self) -> int:
        return len(self._docs)

    def add(self, documents: list[str], ids: list[str], metadatas: list[dict], embeddings: list[list[float]]):
        existing = {d["id"] for d in self._docs}
        new_docs, new_embs = [], []
        for doc, id_, meta, emb in zip(documents, ids, metadatas, embeddings):
            if id_ not in existing:
                self._docs.append({"id": id_, "text": doc, "metadata": meta})
                new_embs.append(emb)
        if not new_embs:
            return
        arr = np.array(new_embs, dtype=np.float32)
        self._embs = arr if self._embs is None else np.vstack([self._embs, arr])
        self._save()

    def search(self, query_emb: list[float], n: int) -> list[dict]:
        if not self._docs or self._embs is None:
            return []
        q = np.array(query_emb, dtype=np.float32)
        q /= np.linalg.norm(q) + 1e-10
        norms = np.linalg.norm(self._embs, axis=1, keepdims=True) + 1e-10
        scores = (self._embs / norms) @ q
        k = min(n, len(self._docs))
        idx = np.argpartition(scores, -k)[-k:]
        idx = idx[np.argsort(scores[idx])[::-1]]
        return [{"text": self._docs[i]["text"], "source": self._docs[i]["metadata"].get("source", "unknown")} for i in idx]


_store    = _VectorStore(STORE_PATH)
_embedder = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    emb = _embedder.encode(query).tolist()
    return _store.search(emb, top_k)


def doc_count() -> int:
    return _store.count()


def get_store() -> _VectorStore:
    return _store


def get_embedder() -> SentenceTransformer:
    return _embedder

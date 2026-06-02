import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.brain import get_store, get_embedder
from core.settings import DATA_DIR, CHUNK_SIZE, CHUNK_OVERLAP

WORDS_PER_CHUNK = int(CHUNK_SIZE * 0.75)
WORDS_OVERLAP   = int(CHUNK_OVERLAP * 0.75)


def chunk_text(text: str) -> list[str]:
    words  = text.split()
    chunks = []
    start  = 0
    while start < len(words):
        chunks.append(" ".join(words[start : start + WORDS_PER_CHUNK]))
        start += WORDS_PER_CHUNK - WORDS_OVERLAP
    return chunks


def main():
    store    = get_store()
    embedder = get_embedder()

    if store.count() > 0:
        print(f"Store already has {store.count()} docs — skipping. Delete store/ to re-index.")
        return

    files = list(DATA_DIR.rglob("*.txt"))
    print(f"Found {len(files)} files in {DATA_DIR}")

    all_docs, all_ids, all_metas = [], [], []
    counter = 0

    for f in files:
        text   = f.read_text(encoding="utf-8", errors="ignore")
        chunks = chunk_text(text)
        source = f.relative_to(DATA_DIR.parent).as_posix()
        print(f"  {source}: {len(chunks)} chunks")
        for i, chunk in enumerate(chunks):
            all_docs.append(chunk)
            all_ids.append(f"c{counter}")
            all_metas.append({"source": source, "chunk": i})
            counter += 1

    print(f"Embedding {len(all_docs)} chunks...")
    batch = 64
    for i in range(0, len(all_docs), batch):
        embs = embedder.encode(all_docs[i : i + batch]).tolist()
        store.add(all_docs[i : i + batch], all_ids[i : i + batch], all_metas[i : i + batch], embs)
        print(f"  {min(i + batch, len(all_docs))}/{len(all_docs)}")

    print(f"Done — {store.count()} chunks indexed at store/")


if __name__ == "__main__":
    main()

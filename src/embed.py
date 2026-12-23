"""Phase 2: embed chunks and persist them in a local ChromaDB collection."""
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_PATH = ROOT / "data" / "chunks.json"
DB_DIR = ROOT / "data" / "chroma"

MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "nimbus_kb"

TEST_QUERIES = [
    "How long do I have to return an item?",
    "Do you ship internationally?",
    "How do I reset my password?",
]


def build_index():
    chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
    model = SentenceTransformer(MODEL_NAME)

    client = chromadb.PersistentClient(path=str(DB_DIR))
    client.delete_collection(COLLECTION_NAME) if COLLECTION_NAME in [c.name for c in client.list_collections()] else None
    collection = client.create_collection(COLLECTION_NAME, metadata={"hnsw:space": "cosine"})

    embeddings = model.encode([c["text"] for c in chunks]).tolist()
    collection.add(
        ids=[c["id"] for c in chunks],
        embeddings=embeddings,
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"]} for c in chunks],
    )
    print(f"Embedded and stored {len(chunks)} chunks in ChromaDB at {DB_DIR}")
    return collection, model


def sanity_check(collection, model):
    print("\n--- Sanity check: sample retrievals ---")
    for q in TEST_QUERIES:
        q_emb = model.encode([q]).tolist()
        res = collection.query(query_embeddings=q_emb, n_results=3)
        print(f"\nQuery: {q}")
        for doc_id, dist in zip(res["ids"][0], res["distances"][0]):
            print(f"  {doc_id}  (distance={dist:.3f})")


def main():
    collection, model = build_index()
    sanity_check(collection, model)


if __name__ == "__main__":
    main()

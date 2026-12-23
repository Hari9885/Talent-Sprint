"""Phase 3: top-k retrieval with a relevance (distance) threshold, plus a
hit-rate check against a small hand-labeled test set.
"""
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "data" / "chroma"
OUT_PATH = ROOT / "outputs" / "retrieval_eval.json"

MODEL_NAME = "all-MiniLM-L6-v2"
COLLECTION_NAME = "nimbus_kb"
TOP_K = 5
DISTANCE_THRESHOLD = 0.75  # cosine distance; lower = more similar. Chunks beyond this are dropped as irrelevant.

_model = None
_collection = None


def _load():
    global _model, _collection
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
        client = chromadb.PersistentClient(path=str(DB_DIR))
        _collection = client.get_collection(COLLECTION_NAME)
    return _model, _collection


def retrieve(query: str, k: int = TOP_K, threshold: float = DISTANCE_THRESHOLD) -> list[dict]:
    model, collection = _load()
    q_emb = model.encode([query]).tolist()
    res = collection.query(query_embeddings=q_emb, n_results=k)

    results = []
    for doc_id, doc, meta, dist in zip(
        res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        if dist <= threshold:
            results.append({"id": doc_id, "source": meta["source"], "text": doc, "distance": dist})
    return results


# (query, expected source-doc prefix) -- hand-labeled against data/raw filenames
TEST_SET = [
    ("How many days do I have to return something I bought?", "returns_01_policy"),
    ("What items can't be returned?", "returns_03_exceptions"),
    ("My couch arrived with a broken leg, what do I do?", "returns_05_damaged_defective"),
    ("How much does standard shipping cost?", "shipping_01_domestic"),
    ("Can you ship to the UK?", "shipping_02_international"),
    ("My package says delivered but I never got it", "shipping_03_tracking"),
    ("What payment methods do you take?", "billing_01_payment_methods"),
    ("I was charged for Nimbus Plus but want to cancel", "billing_03_subscription_charges"),
    ("How do I reset a forgotten password?", "account_02_password_reset"),
    ("How do I permanently delete my account?", "account_04_deletion"),
]


def run_hit_rate_eval():
    hits = 0
    rows = []
    for query, expected_source in TEST_SET:
        results = retrieve(query, k=TOP_K, threshold=1.0)  # no filtering, just measuring ranking
        retrieved_sources = [r["source"] for r in results]
        hit = expected_source in retrieved_sources
        hits += hit
        rows.append({
            "query": query,
            "expected": expected_source,
            "retrieved": retrieved_sources,
            "hit": hit,
        })
        print(f"{'HIT ' if hit else 'MISS'} | {query!r} -> expected {expected_source}, got {retrieved_sources[:3]}")

    hit_rate = hits / len(TEST_SET)
    print(f"\nHit-rate: {hits}/{len(TEST_SET)} = {hit_rate:.0%}")

    OUT_PATH.parent.mkdir(exist_ok=True)
    OUT_PATH.write_text(json.dumps({"hit_rate": hit_rate, "results": rows}, indent=2), encoding="utf-8")
    print(f"Saved eval details to {OUT_PATH}")


if __name__ == "__main__":
    run_hit_rate_eval()

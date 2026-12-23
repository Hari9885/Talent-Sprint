"""Phase 1: load the knowledge base and split it into overlapping chunks.

Chunking is word-count based (not a tokenizer) to avoid an extra dependency
for a weekend project — ~400 words is a reasonable proxy for ~300-500 tokens.
"""
import json
import re
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "chunks.json"

CHUNK_WORDS = 400
OVERLAP_WORDS = 50


def chunk_text(text: str, source: str) -> list[dict]:
    words = text.split()
    chunks = []
    start = 0
    idx = 0
    while start < len(words):
        end = start + CHUNK_WORDS
        chunk_words = words[start:end]
        chunks.append({
            "id": f"{source}::chunk{idx}",
            "source": source,
            "text": " ".join(chunk_words),
        })
        idx += 1
        if end >= len(words):
            break
        start = end - OVERLAP_WORDS
    return chunks


def load_and_chunk() -> list[dict]:
    all_chunks = []
    for path in sorted(RAW_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        all_chunks.extend(chunk_text(text, path.stem))
    return all_chunks


def main():
    chunks = load_and_chunk()
    OUT_PATH.write_text(json.dumps(chunks, indent=2), encoding="utf-8")

    print(f"Ingested {len(sorted(RAW_DIR.glob('*.md')))} source docs -> {len(chunks)} chunks")
    print(f"Saved to {OUT_PATH}")
    print("\n--- Sanity check: first 4 chunks ---")
    for c in chunks[:4]:
        preview = c["text"][:150].replace("\n", " ")
        print(f"[{c['id']}] ({len(c['text'].split())} words)\n  {preview}...\n")


if __name__ == "__main__":
    main()

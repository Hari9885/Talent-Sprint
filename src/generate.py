"""Phase 4: grounded generation — retrieve context, build a prompt that
constrains Gemini to the provided context, and cite which chunks were used.
"""
import json
import os
from pathlib import Path

from google import genai
from google.genai import types

from retrieve import retrieve, TEST_SET

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "outputs" / "sample_qna.json"

MODEL = "gemini-2.5-flash"

SYSTEM_PROMPT = (
    "You are a customer support assistant for Nimbus Home Goods. "
    "Answer the user's question using ONLY the provided context chunks below. "
    "If the context does not contain the answer, say you don't know and suggest "
    "contacting support — do not guess or use outside knowledge. "
    "Cite which source document(s) you used at the end of your answer."
)

_client = None


def _get_client(api_key: str | None = None) -> genai.Client:
    global _client
    if api_key:
        return genai.Client(api_key=api_key)
    if _client is None:
        key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not key:
            raise ValueError("GEMINI_API_KEY (or GOOGLE_API_KEY) not found in environment or arguments.")
        _client = genai.Client(api_key=key)
    return _client


def build_prompt(query: str, chunks: list[dict]) -> str:
    context = "\n\n".join(f"[Source: {c['source']}]\n{c['text']}" for c in chunks)
    return f"Context:\n{context}\n\nQuestion: {query}"


def answer(query: str, k: int = 5, chunks: list[dict] | None = None, api_key: str | None = None) -> dict:
    if chunks is None:
        chunks = retrieve(query, k=k)

    if not chunks:
        return {
            "query": query,
            "answer": (
                "I am sorry, but I do not have enough information in the provided "
                "documentation to answer your question. Please reach out to Nimbus "
                "customer support directly at support@nimbushomegoods.com."
            ),
            "sources_used": [],
        }

    try:
        client = _get_client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL,
            contents=build_prompt(query, chunks),
            config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, max_output_tokens=500),
        )
        ans_text = response.text
    except Exception as e:
        ans_text = f"Error during generation: {e}"

    return {
        "query": query,
        "answer": ans_text,
        "sources_used": [c["source"] for c in chunks],
    }


def main():
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        raise SystemExit(
            "GEMINI_API_KEY (or GOOGLE_API_KEY) is not set. Export it first, e.g.:\n"
            "  export GEMINI_API_KEY=AI...\n"
        )

    results = []
    for query, _expected in TEST_SET:
        result = answer(query)
        results.append(result)
        print(f"Q: {query}\nA: {result['answer']}\nSources: {result['sources_used']}\n{'-'*60}")

    OUT_PATH.parent.mkdir(exist_ok=True)
    OUT_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Saved {len(results)} Q&A pairs to {OUT_PATH}")


if __name__ == "__main__":
    main()

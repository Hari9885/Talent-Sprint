# Project 10 — Customer Query & Response Automation via RAG

**AI Infinity | TalentSprint (Part of Accenture) | Technical Track**

---

## 0. Program Guidelines (from official doc — follow strictly)

- No grading/marks — focus is hands-on learning + mentor feedback.
- Follow the step-wise methodology: Objective → Problem definition → Datasets/inputs → Architecture/workflow → Implementation steps → Expected outcomes.
- Work individually. You may discuss ideas in the breakout room, but **the final report and code must be your own**.
- Prepare/explore before the live session; use the session to implement, clarify doubts, and get mentor feedback — don't start cold.
- Avoid last-minute or incomplete implementations.
- Final submission = **one end-to-end project report** on the LMS, within 7 days of the session, containing:
  1. Project objective
  2. Problem statement
  3. Datasets used + short description
  4. Tools used
  5. Solution approach
  6. Implementation steps (detailed)
  7. Outputs/results (with screenshots)
  8. Learnings
  9. Specific challenges faced
  10. Future scope
  11. Summary and conclusions
  12. References
- Reviewers reward: a tightly scoped problem statement, a clean logical flow (objective → approach → workflow → outcome), clear diagrams, and outcomes that are *explained*, not just shown.

---

## 1. Objective

Build a Retrieval-Augmented Generation (RAG) system that answers customer support queries by retrieving relevant context from a company knowledge base (FAQs / policy docs / product manuals) and generating grounded, accurate responses using an LLM — instead of relying on the LLM's parametric memory alone.

**Success criteria for the weekend:**
- End-to-end pipeline runs locally: ingest → embed → retrieve → generate → answer.
- A simple interface (CLI or minimal web UI) to ask questions and see the retrieved context + generated answer.
- Report-ready outputs: sample Q&A pairs, retrieval accuracy notes, and at least one diagram.

---

## 2. Problem Statement

Customer support teams field repetitive queries answerable from existing documentation, but plain LLM chatbots either hallucinate or lack access to company-specific/current information. This project builds a RAG pipeline that grounds LLM responses in a real (or realistic sample) knowledge base, so answers are accurate, traceable to source documents, and easy to audit.

---

## 3. Datasets / Inputs

Pick ONE realistic corpus (keep it small — 20-50 documents/FAQ entries is enough for a weekend):

- **Option A (recommended, fastest):** A public customer-support FAQ dataset, e.g. Bitext Customer Support dataset (Kaggle/HuggingFace) — intents + Q&A pairs.
- **Option B:** Build your own mini knowledge base — 15-25 markdown/text files covering a fictional company's policies (returns, shipping, billing, account issues).
- **Option C:** Airline/e-commerce support dataset from Kaggle.

Document this choice explicitly in the report ("Datasets" section) with source link + 2-3 line description.

---

## 4. Tools & Stack

| Component | Tool | Why |
|---|---|---|
| Language | Python 3.11+ | standard for RAG prototyping |
| Embeddings | `sentence-transformers` (all-MiniLM-L6-v2) or OpenAI/Anthropic embeddings API | free/local option keeps it self-contained |
| Vector store | ChromaDB (local, no server needed) | simplest to set up in a weekend |
| LLM | Claude (Anthropic API) via `anthropic` SDK | already available; strong instruction following |
| Orchestration | LangChain **or** plain Python (no framework) | plain Python recommended — easier to explain in report, fewer black boxes |
| Interface | Streamlit (simple web UI) or CLI | Streamlit gives good screenshots for the report |
| Eval | Manual + simple retrieval-hit-rate check | keep evaluation lightweight but present |

Keep the stack framework-light: a from-scratch pipeline (no LangChain) is easier to explain to a mentor and demonstrates you understand each RAG step, not just an API.

---

## 5. Architecture / Workflow

```
                     ┌─────────────────────┐
                     │   Knowledge Base     │
                     │  (FAQs / docs / txt) │
                     └──────────┬──────────┘
                                │  chunk + embed
                                ▼
                     ┌─────────────────────┐
                     │   Vector Store       │
                     │   (ChromaDB)         │
                     └──────────┬──────────┘
                                │  top-k similarity search
      User Query ──────────────┤
                                ▼
                     ┌─────────────────────┐
                     │  Retrieved Context   │
                     │   (top 3-5 chunks)   │
                     └──────────┬──────────┘
                                │  inject into prompt
                                ▼
                     ┌─────────────────────┐
                     │   LLM (Claude API)   │
                     │  grounded generation │
                     └──────────┬──────────┘
                                ▼
                        Final Answer
                    (+ source references)
```

Include this diagram (redrawn/cleaned) in the final report — this satisfies the "Effective Use of Diagrams" feedback metric.

---

## 6. Implementation Phases (build in this order with Claude Code)

### Phase 1 — Environment & Data Ingestion
- Set up project structure (`/data`, `/src`, `/notebooks`, `/outputs`).
- Create virtual environment, install deps (`chromadb`, `sentence-transformers`, `anthropic`, `streamlit`, `pandas`).
- Load chosen dataset into `/data/raw/`.
- Write `src/ingest.py`: parse the corpus into clean text chunks (chunk size ~300-500 tokens, slight overlap).
- **Checkpoint:** print/log number of chunks created; sanity-check 3-4 chunks manually.

### Phase 2 — Embedding & Vector Store
- Write `src/embed.py`: embed all chunks with `sentence-transformers` (or an embeddings API).
- Store embeddings + metadata (source doc, chunk id) in ChromaDB (persisted locally).
- **Checkpoint:** run a test query, confirm top-k nearest chunks returned are actually topically relevant — log 3 example queries with their retrieved chunks.

### Phase 3 — Retrieval Pipeline
- Write `src/retrieve.py`: given a query, embed it and fetch top-k (k=3-5) chunks from ChromaDB.
- Add simple relevance filtering (similarity score threshold) to avoid injecting irrelevant context.
- **Checkpoint:** build a small test set of 8-10 sample questions with expected source docs; measure retrieval hit-rate (did the right doc show up in top-k?).

### Phase 4 — Generation (LLM Integration)
- Write `src/generate.py`: construct a grounded prompt — system instruction ("answer only using the provided context; say you don't know if the context doesn't cover it") + retrieved chunks + user query.
- Call Claude API, return answer + cite which source chunk(s) were used.
- **Checkpoint:** run the same 8-10 test questions end-to-end; save input/output pairs to `/outputs/sample_qna.json` for the report.

### Phase 5 — Interface, Evaluation & Report Prep
- Build a minimal Streamlit app (`app.py`): text box for the query, displays retrieved context + generated answer side by side.
- Add a lightweight eval note: retrieval hit-rate %, 2-3 failure cases and why they failed (e.g. paraphrased query, missing doc).
- Take clean screenshots of: the architecture diagram, the Streamlit UI with a real query, and one failure case.
- Draft the report sections (see Section 0 checklist above) using outputs generated in Phases 1-4.

---

## 7. Expected Outcomes

- A working local RAG demo answering customer queries with source-grounded responses.
- Measurable retrieval hit-rate on a small test set (aim: document it honestly, even if imperfect — e.g. "7/10 correct retrievals").
- A short discussion of failure modes (ambiguous queries, chunking losing context, embedding model limitations) — this maps directly to the "Learnings" and "Specific challenges faced" report sections.
- Clear articulation of business impact: reduced first-response time, consistency of answers, deflection of repetitive tickets.

---

## 8. Notes for Claude Code (Opus 5) session

- Keep implementation dependency-light and readable — a mentor should be able to follow the code without needing to understand a heavy framework.
- Prioritize getting Phase 1-4 working end-to-end on a tiny dataset (5-10 docs) FIRST, then scale up the corpus — don't get blocked polishing ingestion before you've proven the pipeline works.
- Log everything (chunks created, retrieval results, generation outputs) to `/outputs/` as you go — these logs become report evidence, so treat this as documentation-as-you-build, not an afterthought.
- Stop and re-scope if any single phase is eating more than ~2-3 hours — this is a weekend project, not a production system.

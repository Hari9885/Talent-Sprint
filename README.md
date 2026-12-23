# Project 10: Customer Query & Response Automation via RAG

**AI Infinity | TalentSprint (Part of Accenture) | Technical Track**
**Candidate:** SreeLatha Mutyala

This repo has two parts:

| Part | What it is | Status |
|---|---|---|
| **A. n8n implementation** (official Project 10 spec) | Two n8n workflows: Google Drive → Pinecone ingestion, and Chat → AI Agent (Gemini 2.5 Flash + Pinecone) → Respond to Chat → Google Sheets audit log. Corpus: *Product XSound Pro Headphones* manual. | **Submitted project.** Start here. |
| **B. Local Python RAG prototype** (optional) | Plain-Python pipeline: chunk → embed (`all-MiniLM-L6-v2`) → ChromaDB → retrieve → Gemini, with a Streamlit UI. Corpus: a separate 22-document sample support knowledge base for a fictional store, *Nimbus Home Goods*. | Extra work. Not the XSound corpus. |

---

## Part A: n8n implementation (submitted)

### Files
| Path | Contents |
|---|---|
| `n8n_workflows/workflow_1_vector_store.json` | Ingestion: Google Drive Trigger → Download File → Pinecone Vector Store (insert) with HuggingFace embeddings, Default Data Loader, Recursive Character Text Splitter (250 / 50). |
| `n8n_workflows/workflow_2_customer_support.json` | Chat: Chat Trigger → AI Agent (Gemini `gemini-2.5-flash`, temperature 0.2) with Pinecone tool (top-K 4) → Respond to Chat → Append to Google Sheets. |
| `Project 10 - Customer Query & Response Automation via RAG - SreeLatha Mutyala.pdf` | Submission report (12 TalentSprint sections, with screenshots). |
| `Project_10_Report.md` | Markdown source of the same report. |
| `build_official_n8n_report_pdf.py` | Rebuilds the PDF from the screenshots in `assets/` using headless Chrome. |
| `assets/n8n_screenshots/` | Workflow canvases, Pinecone console, chat test, Google Sheets log. |

### Reproduce on your laptop
1. Create an n8n instance (n8n Cloud, or self-hosted with `npx n8n` / Docker).
2. In n8n, choose **Workflows → Import from file** and import both JSON files.
3. Create these credentials and attach them to the matching nodes:
   - **Google Drive OAuth2** and **Google Sheets OAuth2** (Client ID/Secret from Google Cloud Console; self-hosted needs a redirect URL).
   - **Pinecone API** key. Create index `my-product-files`: 768 dimensions, cosine metric, serverless, AWS `us-east-1` (Virginia).
   - **HuggingFace Inference** token (model `sentence-transformers/distilbert-base-nli-mean-tokens`, 768 dimensions).
   - **Google Gemini (PaLM) API** key from Google AI Studio.
4. Google Drive: create folder `DOCS_FOR_RAG` and upload `Product XSound Pro Headphones.pdf`. Create a Google Sheet named `Customer_Query_Audit_Log` with a tab named `Interactions` and the columns `Query`, `Response`, `Timestamp`.
5. Run Workflow 1 once (**Execute workflow**). It should index 24 chunks. Do not re-run it unless the PDF changes, to avoid duplicate vectors.
6. Open Workflow 2 and click **Chat** to test:
   - "What colors are available?"
   - "How long does the battery last with ANC on/off?"
   - "What modes of noise cancellation are supported?"
   - "Can I use this for deep sea diving?" (should return the fallback: *I cannot find the answer in the available resources.*)

Each chat turn appends a row to the Google Sheet.

### Note on the embedding model
The prescribed spec allows either HuggingFace (768-dim) or OpenAI `text-embedding-3-small` (512-dim). This submission uses HuggingFace. The Pinecone index dimension must match the embedding model.

---

## Part B: Local Python RAG prototype (optional)

Uses a sample knowledge base (`data/raw/`, 22 markdown files for *Nimbus Home Goods*). It is separate from the n8n submission and does not use the XSound manual.

### Requirements
- Python 3.11 or newer. Verified 2026-12-23 on Python 3.13 (macOS) in a fresh venv with `requirements.txt`.
- A Gemini API key, only for the generation step and the UI's live answers.

### Setup (fresh clone)
The `venv/` folder is not included. Create a new one on your machine:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then set GEMINI_API_KEY in .env
```

`requirements.txt` pins large packages (torch, sentence-transformers). The first install takes a while and needs several GB of disk.

### Run
```bash
python src/ingest.py     # chunk data/raw/*.md -> data/chunks.json
python src/embed.py      # embed chunks into data/chroma/ (ChromaDB)
python src/retrieve.py   # retrieval hit-rate on 10 labelled queries -> outputs/retrieval_eval.json
python src/generate.py   # grounded Gemini answers -> outputs/sample_qna.json (needs GEMINI_API_KEY)
streamlit run app.py     # UI at http://localhost:8501
```

`data/chroma/` is included, so `embed.py` is only needed after changing the corpus. `retrieve.py` and `generate.py` need the same embedding model (`all-MiniLM-L6-v2`).

### Files
```
app.py                  Streamlit UI
src/ingest.py           chunking (400 words, 50 overlap)
src/embed.py            embeddings + ChromaDB index
src/retrieve.py         top-K cosine retrieval (distance threshold 0.75) + hit-rate eval
src/generate.py         grounded Gemini answer with source citations
data/raw/               22 sample support documents
outputs/                eval results and sample Q&A
instructions.md         original project brief (written for a Claude-based build; implementation uses Gemini)
```

### Known limits
- `outputs/query_response_log.csv` was compiled by hand from the n8n Google Sheet run. No script in `src/` produces it.
- The hit-rate test set is small (10 queries), so the 100% result is not a broad benchmark.
- `src/generate.py` and the live answers in the UI need a Gemini key; the Gemini step was not run in the 2026-12-23 check.

---

## Troubleshooting
- **`ImportError` for torch on a new machine:** the old `venv/` was built on another machine and is not portable. Delete it and follow Setup above.
- **`GEMINI_API_KEY ... not set`:** copy `.env.example` to `.env` and add your key, or export it in the shell.
- **Pinecone dimension error in n8n:** the index dimension must equal the embedding model's output (768 for the HuggingFace model used here).
- **Chat hangs in n8n:** Chat Trigger's *Response Mode* must be *Using Response Nodes*, and the Respond to Chat node must come right after the AI Agent.

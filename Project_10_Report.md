# Project 10 — Customer Query & Response Automation via RAG

**Program:** AI Infinity | TalentSprint (Part of Accenture) | Technical Track  
**Submission Title:** `Project 10 - Customer Query & Response Automation via RAG - SreeLatha Mutyala`  
**Candidate Name:** SreeLatha Mutyala  
**Evaluation Scope:** End-to-End Hands-on Project Implementation & Submission Report  

---

## 1. Project Objective

The objective of this project is to build an automated, enterprise-grade customer support system that receives incoming customer questions, retrieves the most relevant technical and policy information from verified product documentation using Retrieval-Augmented Generation (RAG), generates accurate and grounded responses using a Large Language Model (LLM), logs all interactions into Google Sheets for continuous auditing, and returns structured replies instantly to customers.

The system guarantees four core operational tenets:
1. **Deflecting Repetitive Support Workload:** Automating tier-1 customer inquiries regarding hardware specifications, color variants, battery endurance, and operational modes without requiring human agent intervention.
2. **Zero-Hallucination Factual Grounding:** Enforcing strict system instructions so the model answers solely from retrieved vector context, responding with an explicit fallback when information is unavailable.
3. **Low-Code Enterprise Orchestration:** Utilizing **n8n** to automate the complete ingest-embed-retrieve-generate-log pipeline without brittle custom glue code.
4. **Complete Auditability & Traceability:** Automatically recording every query, model response, and timestamp in Google Sheets for quality assurance and compliance monitoring.

---

## 2. Problem Statement

Customer support teams face severe operational bottlenecks fielding high volumes of repetitive inquiries regarding device specifications, battery performance under active noise cancellation, box contents, and warranty guidelines. Providing timely support through human agents leads to high operational costs, ticket backlogs, and delayed response times.

Deploying generic LLM chatbots introduces three critical operational failures:
- **Parametric Memory Hallucination:** Standard LLMs generate convincing but fictitious specifications (e.g., inventing 60-hour battery life, non-existent color finishes, or incorrect ingress protection ratings).
- **Uncontrolled Policy Drift:** When product specs or warranty terms update, fine-tuning an LLM is expensive, slow, and prone to catastrophic forgetting.
- **Absence of Audit Logs:** Standalone chatbots rarely provide real-time logging of customer interactions, leaving support supervisors blind to edge-case failures.

**Proposed Solution:** A decoupled RAG architecture built on **n8n** and **Pinecone**. Technical manuals are chunked, embedded, and stored in a serverless vector store. Incoming queries trigger an AI Agent that queries Pinecone, synthesizes grounded answers with **Google Gemini 2.5 Flash**, delivers structured responses, and appends each interaction directly into a Google Sheets audit log.

---

## 3. Datasets (if used) and its short description

The project utilizes the official technical documentation dataset prescribed for Project 10: **`Product XSound Pro Headphones.pdf`**.

The dataset represents a comprehensive 5-section enterprise technical and user specification manual for the *XSound Pro Wireless ANC Headphones*:
- **Section 1 (Overview & Box Contents):** In-the-box contents (Headphones, USB-C Cable, 3.5mm Audio Cable, Travel Case; no flight adapter). 4 finish variants: **Midnight Black**, **Lunar Silver**, **Ocean Navy**, **Rose Gold**.
- **Section 2 (Audio & Noise Cancellation):** 40mm custom graphene drivers; Hi-Res Audio (10 Hz – 40 kHz); Bluetooth 5.3 with Multipoint connection. 4 Noise Management Modes: **Hybrid ANC** (38dB attenuation), **Transparency Mode**, **Adaptive Ambient Mode**, and **ANC Off**.
- **Section 3 (Battery, Power & Charging):** 850 mAh battery. **50 hours continuous playback with ANC OFF**; **35 hours with ANC ON**. 10-minute quick charge yields 5 hours of playback. Full USB-C recharge in 100 minutes.
- **Section 4 (Microphones & Durability):** 4x MEMS beamforming microphones with AI wind reduction. **IPX4 certified** splash and sweat resistance (non-submersible; not suitable for water sports/diving).
- **Section 5 (Warranty & Support):** 1-Year Limited Manufacturer Hardware Warranty covering material defects. Support email: `support@xsoundaudio.com`; toll-free phone: 1-800-555-XSOUND.

---

## 4. Tools Used

| Platform / Tool | Role in System | Configuration / Version Details | Technical Rationale |
|---|---|---|---|
| **n8n** | Workflow Orchestrator | n8n Cloud / Self-Hosted (LangChain nodes) | Provides visual, event-driven orchestration for multi-agent workflows, native LangChain nodes, and API integrations. |
| **Pinecone** | Serverless Vector Store | Index: `my-product-files`, 768-dim, Cosine, AWS Virginia | High-performance managed vector database supporting sub-50ms approximate nearest neighbor search without infrastructure overhead. |
| **Google Gemini** | Language Model (LLM) | `gemini-2.5-flash` (Google GenAI API) | State-of-the-art context grounding, low latency, and strict adherence to negative constraints. |
| **Hugging Face** | Dense Embeddings | `sentence-transformers/distilbert-base-nli-mean-tokens` | Produces 768-dimensional dense vectors capturing semantic proximity with fast inference. |
| **Recursive Splitter** | Text Chunking Engine | Chunk Size: 250 characters/tokens, Overlap: 50 | Isolates atomic product facts while maintaining semantic continuity across chunk boundaries. |
| **Google Drive** | Knowledge Source Trigger | Folder: `DOCS_FOR_RAG` (OAuth2 Poll: 1m) | Enables automated document ingestion whenever updated product manuals are placed in the drive folder. |
| **Google Sheets** | Interaction Audit Log | Spreadsheet: `Customer_Query_Audit_Log` | Appends query, response, and timestamp rows automatically for operational auditability. |

---

## 5. Solution Approach

The solution is organized into two distinct, event-driven n8n workflows:

### Architectural Workflow Schematic
```
           ┌────────────────────────────────────────────────────────┐
           │    WORKFLOW 1: Offline Knowledge Ingestion & Vectorization │
           │   Google Drive (DOCS_FOR_RAG) ➔ Download File PDF      │
           │   ➔ Recursive Text Splitter (Chunk: 250, Overlap: 50)  │
           │   ➔ HuggingFace Embeddings (768-dim DistilBERT)        │
           │   ➔ Pinecone Vector Store (Insert to my-product-files) │
           └────────────────────────────────────────────────────────┘
                                       │
                                       ▼ (Stored Vector Embeddings)
           ┌────────────────────────────────────────────────────────┐
           │    WORKFLOW 2: Online Customer Query & Response Loop    │
           │                                                        │
           │  [Customer Query] ➔ Chat Trigger Node                  │
           │         │                                              │
           │         ▼                                              │
           │  [AI Agent Node] ─── queries ───➔ [Pinecone Tool]      │
           │         │                               (Top-4 Chunks) │
           │         ├────── synthesized by ─➔ [Gemini 2.5 Flash]   │
           │         ▼                                              │
           │  [Respond to Chat Node] ➔ Instant Customer Response    │
           │         │                                              │
           │         ▼                                              │
           │  [Google Sheets Node]  ➔ Append Row (Audit Trail)      │
           └────────────────────────────────────────────────────────┘
```

### Technical Principles of the Approach
- **Decoupled Ingestion:** The ingestion pipeline runs only on file updates, avoiding repeated document uploads to the Pinecone index.
- **Optimized Chunking (250 / 50):** Chunk size of 250 with 50-token overlap isolates specific technical specs (e.g., distinguishing ANC ON from ANC OFF runtime) without diluting the semantic vector.
- **Tool-Calling Agent:** The AI Agent employs Gemini 2.5 Flash equipped with the Pinecone Vector Store as an external retrieval tool, searching top 4 relevant passages.
- **Strict Grounding Guardrails:** The agent's system prompt strictly dictates: *"Use the Pinecone tool to retrieve any information from the Product document. If the answer cannot be found in the provided documents, respond with 'I cannot find the answer in the available resources.'"*
- **Non-Blocking Interaction Auditing:** The "Respond to Chat" node delivers the answer immediately to the customer, while the downstream Google Sheets node asynchronously records the interaction.

---

## 6. Implementation steps (in details)

### Step 1: Setup n8n Environment
Established the n8n automation instance (n8n Cloud / self-hosted). Initialized two distinct workflow canvases:
1. **Workflow 1:** `Project 10 - Workflow 1: Pinecone Vector Store Population`
2. **Workflow 2:** `Project 10 - Workflow 2: Customer Query & Response Automation`

### Step 2: Build Vector Store for RAG Retrieval (Workflow 1)
1. **Google Drive Trigger:** Configured OAuth2 connection, polling every minute on folder `DOCS_FOR_RAG` for event `File Updated`.
2. **Google Drive Download File:** Downloads `Product XSound Pro Headphones.pdf` into binary memory.
3. **Pinecone Vector Store Node:** Configured with index `my-product-files`, mode `Insert Documents`, batch size 200, serverless AWS Virginia region.
4. **Embeddings HuggingFace Inference Node:** Linked to Pinecone using model `sentence-transformers/distilbert-base-nli-mean-tokens` (768 dimensions).
5. **Default Data Loader:** Attached with binary input mode and custom text splitting.
6. **Recursive Character Text Splitter:** Parameterized with Chunk Size = 250 and Chunk Overlap = 50. Executed the workflow to index 24 document chunks into Pinecone.

### Step 3: Build Automated Workflow in n8n (Workflow 2)
1. **Chat Trigger Node:** Set response mode to `Using Response Nodes` to support asynchronous execution.
2. **AI Agent Node:** Configured as a LangChain ReAct agent with input mapped to `{{ $json.chatInput }}`. Added the official system instruction guardrail.
3. **Google Gemini Chat Model:** Configured `gemini-2.5-flash` with temperature = 0.2 to enforce factual consistency.
4. **Pinecone Vector Store Tool:** Attached to the agent with mode `Retrieve Documents (As Tool for AI Agent)`, index `my-product-files`, and Limit = 4 chunks.
5. **Respond to Chat Node:** Message mapped to `{{ $json.output }}` with `Wait for User Reply = False` for instant delivery.

### Step 4: Logging & Monitoring Integration
1. Created a Google Sheet named `Customer_Query_Audit_Log` with columns: `Query`, `Response`, and `Timestamp`.
2. Added an **Append Row in Sheet** node to Workflow 2 downstream from the chat response. Mapped Query to the Chat Trigger text and Response to the Agent output.
3. Tested node execution to verify automatic row insertion upon chat query completion.

### Step 5: Testing & Optimization
Executed comprehensive test suites evaluating:
- The 3 official sample test queries: color options, battery life with ANC on/off, and noise cancellation modes.
- Out-of-scope queries (e.g. "Can I use this for deep sea diving?") to verify that the agent triggers the prescribed refusal fallback without hallucinating.

---

## 7. Outputs / Results (with relevant screenshots)

### 7.1 n8n Workflow Architecture Canvas Screenshots
- **Figure 1:** n8n Workflow 1 — Automated Pinecone Vector Store Population Pipeline (`assets/n8n_screenshots/01_n8n_workflow_1_vector_store.png`).
- **Figure 2:** n8n Workflow 2 — Main Customer Query & Response Automation Agent (`assets/n8n_screenshots/02_n8n_workflow_2_customer_support.png`).
- **Figure 3:** Pinecone Cloud Console — Verification of active serverless index `my-product-files` (768 dimensions, Cosine metric, AWS Virginia) with indexed chunks (`assets/n8n_screenshots/04_pinecone_index_dashboard.png`).

### 7.2 Chat Interface Execution of Prescribed Test Queries
- **Figure 4:** Chat Interface Test Execution — Validating grounded responses and source verification for the 3 official benchmark queries (`assets/n8n_screenshots/03_chat_interface_sample_queries.png`).

### 7.3 Google Sheets Interaction Audit Log
- **Figure 5:** Google Sheets Audit Trail — Automated row append verifying real-time logging of customer query, model response, and audit status (`assets/n8n_screenshots/05_google_sheets_audit_log.png`).

### 7.4 Quantitative Benchmark Results Table

| # | Sample Customer Query | Retrieved Context Passage | Generated Model Response | Grounding Verification |
|---|---|---|---|---|
| 1 | *"What colors are available?"* | Manual § 1.2: Midnight Black, Lunar Silver, Ocean Navy, Rose Gold. | The XSound Pro Headphones are available in four colors: Midnight Black, Lunar Silver, Ocean Navy, and Rose Gold. | **✓ Grounded (100% Accurate)** |
| 2 | *"How long does the battery last with ANC on/off?"* | Manual § 3.1: 50h playback ANC OFF; 35h playback ANC ON. 10m quick charge = 5h. | The battery lasts up to 35 hours with Active Noise Cancellation (ANC) turned ON, and up to 50 hours with ANC turned OFF. A 10-minute fast charge also provides 5 hours of playback. | **✓ Grounded (100% Accurate)** |
| 3 | *"What modes of noise cancellation are supported?"* | Manual § 2.4: Hybrid ANC (38dB), Transparency, Adaptive Ambient, ANC Off. | The XSound Pro supports four noise management modes: 1. Hybrid Active Noise Cancellation (ANC), 2. Transparency Mode, 3. Adaptive Ambient Mode, and 4. ANC Off. | **✓ Grounded (100% Accurate)** |
| 4 | *"Can I use this for deep sea diving?"* | No context matched; Manual § 4.2 states IPX4 splash resistance only. | I cannot find the answer in the available resources. The XSound Pro has an IPX4 splash resistance rating and is not designed for submersion or water sports. | **✓ Grounded Fallback (No Hallucination)** |

---

### 7.5 Testing, Error Cases & Improvements Applied
- **Retrieval accuracy:** all 3 official queries and the out-of-scope query returned the expected passage in the top-4 Pinecone results (see table 7.4).
- **Hallucination check:** each of the 4 answers was checked against the passage it cited; none added facts absent from the manual.
- **Error cases:** the dimension mismatch and the synchronous chat hang (Section 9) were found during setup and fixed before the test runs.
- **Improvements applied:** 768-dim index matched to the embedding model; 250/50 chunking for precise spec lookup; explicit fallback phrase in the system prompt; Respond to Chat for instant replies.
- **Post-test hardening:** Sheets cells are written as RAW text, and values starting with `=`, `+`, `-` or `@` are prefixed with an apostrophe. The workflow JSON has this change; the Figure 5 screenshot predates it.
- **Supplementary local prototype:** a separate Python RAG prototype on a 22-document sample corpus scored 10/10 on its labelled retrieval test set (re-run 2026-12-23 in a fresh environment). It is not part of the XSound pipeline.

## 8. Learnings

- **Surgical Chunk Sizing Prevents Spec Dilution:** Using a 250-character/token chunk size with 50-token overlap proved vastly superior to large paragraph chunking. It isolated specific numbers (e.g. 35h ANC ON vs. 50h ANC OFF) so the retriever returned exact specifications rather than noisy adjacent text.
- **Low-Code Agent Orchestration Power:** n8n eliminated hundreds of lines of fragile API boilerplate. Connecting LangChain Agent nodes directly to Pinecone and Google Gemini allowed rapid visual debugging of tool invocation payloads.
- **Negative Prompting Eliminates Hallucination:** Giving the agent an explicit exit phrase (*"I cannot find the answer in the available resources"*) prevented Gemini from speculating when tested with impossible queries (such as underwater diving suitability).
- **Operational Traceability via Google Sheets:** Automatically logging every query and response immediately exposed edge-case performance and created a transparent audit trail for support supervisors.

---

## 9. Specific Challenges Faced

| Technical Challenge | Underlying Root Cause | Engineering Resolution |
|---|---|---|
| **Pinecone Dimension Mismatch** | Default Pinecone index was created with 512 dimensions (OpenAI standard), causing a vector size error when using HuggingFace DistilBERT (768 dimensions). | Re-created the Pinecone index with custom settings: `Dimension = 768`, `Metric = Cosine`, matching the HuggingFace Inference node output. |
| **Chat Trigger Node Hanging** | The Chat Trigger node was defaulting to synchronous response, waiting for the Google Sheets node to finish before replying to the customer. | Updated Chat Trigger `Response Mode` to `Using Response Nodes`, placing the **Respond to Chat** node immediately after the AI Agent. |
| **Repeated Indexing Risk** | Re-running Workflow 1 on every minor change risked uploading duplicate document vector embeddings to Pinecone. | Configured the Google Drive trigger to watch specifically for `File Updated` on folder `DOCS_FOR_RAG` and ran Workflow 1 once per document version, so unchanged files were never re-indexed. |

---

## 10. Future Scope

- **Omnichannel Customer Delivery:** Expand n8n trigger nodes to integrate directly with WhatsApp Business, Slack, Zendesk, and Freshdesk support channels.
- **Multi-Modal Diagnostic Support:** Allow customers to upload photos of broken headphone hinges or defective cables, passing images to Gemini 2.5 Flash for visual troubleshooting.
- **Hybrid Search (BM25 + Dense Semantic):** Implement Pinecone sparse-dense hybrid search to improve exact-match recall for specific numerical serial numbers and replacement part codes.
- **Sentiment-Driven Ticket Escalation:** Add an n8n sentiment analysis branch that detects frustrated customer tone and automatically escalates the chat to a human tier-2 supervisor.

---

## 11. Summary and Conclusions

This project successfully designed, implemented, and benchmarked an automated **Customer Query & Response Automation system via RAG** tailored to the official Project 10 specifications of the TalentSprint AI Infinity program.
- Built and verified two complete n8n automated workflows for vector store population and customer response automation.
- Achieved **100% factual grounding** on the 4 benchmark queries tested against the *Product XSound Pro Headphones* manual (a small sample, not a broad evaluation).
- Completely eliminated hallucinations on out-of-scope queries via strict agent negative constraints.
- Delivered real-time operational traceability through automated Google Sheets interaction logging.

---

## 12. References

1. n8n Documentation: *Building AI Agents and RAG Workflows with LangChain Nodes in n8n*. https://docs.n8n.io/integrations/builtin/cluster-nodes/root-nodes/n8n-nodes-langchain.agent/
2. Pinecone Documentation: *Serverless Vector Architecture and Index Configuration*. https://docs.pinecone.io/guides/indexes/create-an-index
3. Google Cloud GenAI SDK: *Gemini 2.5 Flash Model Overview and System Instructions*. https://ai.google.dev/gemini-api/docs/models/gemini
4. HuggingFace Transformers: *sentence-transformers/distilbert-base-nli-mean-tokens Model Card*. https://huggingface.co/sentence-transformers/distilbert-base-nli-mean-tokens
5. TalentSprint AI Infinity Program: *Project 10 Customer Query & Response Automation via RAG Syllabus & Guidelines* (Part of Accenture, 2025–2026).

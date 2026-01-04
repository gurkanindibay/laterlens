# LaterLens — GenAI 'Watch & Read Later' Summarizer

**Concise name (primary):** LaterLens
**Short alternatives:** WatchRead, LaterBrief, TL;LR (Later)

---

## Goal
Turn your "watch it later" YouTube items and "read later" Medium/Substack articles into short, accurate, searchable summaries and highlights so you can consume saved content fast.

---

## Architecture (concise)

### High-level flow
1. **Connectors / Ingest** — pull items from YouTube watch-later and "read later" lists (Medium/Substack).
2. **Fetcher** — download video/audio or article HTML.
3. **Preprocessor** — extract text (HTML -> text) or transcribe audio (video -> speech -> text), chunk long content, detect language.
4. **Embedding & Indexing** — generate embeddings and store in a vector DB for search and similarity.
5. **Summarizer / LLM** — use a retrieval-augmented summarization pipeline to produce short, medium, and long summaries plus highlights and timestamps (for videos).
6. **Storage & Metadata** — store original fetched content, processed text, summaries, and metadata (source, publish date, tags).
7. **Frontend / API** — present summaries, let users request re-summaries, set preferences and review history.
8. **Scheduler / Queue** — background tasks for regular ingestion, re-summarization, rate-limit handling.

---

## ASCII diagram

```
+---------+     +---------+     +------------+     +-------------+
| YouTube | --> | Fetcher | --> | Transcriber| --> | Preprocessor|
| Watch-L |     | /Scraper|     | (speech->txt)|   | (chunking)  |
+---------+     +---------+     +------------+     +------+------+
                                                           |
+---------+     +---------+     +------------+             v
| Medium/  | --> | Fetcher | --> | HTML->Text | --> +-----------------+
| Substack |     | /API    |     +------------+     | Embedding & DB  |
+---------+     +---------+                         +--------+--------+
                                                           |
                                                     +-----v------+
                                                     | Summarizer | --> API / Frontend
                                                     +------------+
```

---

## Mermaid diagram

```mermaid
flowchart LR
  A[YouTube Watch-Later / Medium / Substack] --> B[Connectors]
  B --> C[Fetcher / Downloader]
  C --> D{Content Type}
  D -->|Video| E[Transcription (ASR)]
  D -->|Article| F[HTML -> Text]
  E --> G[Preprocessor (clean, chunk)]
  F --> G
  G --> H[Embedding Service]
  H --> I[Vector DB (search/index)]
  I --> J[Retrieval + LLM Summarizer]
  J --> K[Storage: Summaries & Metadata]
  K --> L[API / Frontend]
  subgraph Background
    B --> M[Scheduler/Queue]
    M --> C
  end
```

---

## Technology selection (recommended stack)

### Connectors
- **YouTube:** YouTube Data API v3 for metadata + youtube-dl or yt-dlp for fetching video/audio.
- **Medium/Substack:** Official APIs where available; otherwise lightweight headless fetcher (Puppeteer or Playwright) or RSS parsing for saved items.

### Fetch & Transcription
- **Video download:** `yt-dlp` (reliable and scriptable).
- **ASR (speech-to-text):** OpenAI Whisper (open-source or hosted), or cloud STT (Google Speech-to-Text, Azure Speech) for higher accuracy and language coverage.

### Preprocessing
- **HTML -> text:** Readability libraries (readability-lxml or Mercury-like extractors) and language detection (fasttext/langdetect).
- **Chunking:** token-aware chunking (e.g., 1–2k token chunks) with overlaps for RAG.

### Embeddings & Vector DB
- **Embeddings:** OpenAI embeddings, cohere, or open-source embedding models (e.g., Sentence Transformers) depending on privacy/cost.
- **Vector DB:** Pinecone, Weaviate, Milvus, or PGVector (Postgres) depending on scale and hosting preferences.

### LLM Summarizer / RAG
- **LLM:** OpenAI (gpt-4o/gpt-4o-mini) or Anthropic Claude for hosted; local options: Llama 2 / Mistral with a RAG layer if you prefer on-prem.
- **RAG framework / Orchestration:** LangChain, LlamaIndex, or custom pipeline using HTTP APIs.

### Backend & Orchestration
- **Language:** Python (FastAPI) or Node.js (TypeScript + NestJS). Python has richer ML ecosystem (LangChain integrations).
- **Task Queue:** Redis + Celery, or RQ, or Prefect/Temporal for complex workflows.
- **Storage:** S3-compatible object storage for raw video/audio and processed text; Postgres for relational metadata.

### Frontend
- **Framework:** React with Next.js or Vite; small UI for saved items, summaries, search, and playback with timestamped highlights.

### Infrastructure & DevOps
- **Containerization:** Docker; orchestrate with Kubernetes (k3s for small infra) or managed container services.
- **CI/CD:** GitHub Actions.
- **Hosting:** Vercel (frontend), Render/Heroku/AWS/GCP for backend; or a unified cloud provider if you want fewer moving parts.

### Observability & Security
- **Monitoring:** Prometheus + Grafana or a managed stack (Datadog).
- **Logging & Tracing:** ELK / OpenSearch or hosted alternatives.
- **Security:** OAuth2 for YouTube/Medium account access, encrypt sensitive data at rest, rate-limit connector actions.

---

## Design notes & trade-offs
- **Privacy vs cost:** Hosted LLMs simplify dev but send data to third parties. If privacy is a concern, use on-prem models and embeddings.
- **Latency vs quality:** Pre-generate summaries in background for saved items; allow on-demand re-summarize for custom prompts.
- **Scalability:** Start with PGVector for low cost and migrate to Pinecone/Weaviate as need grows.
- **Accuracy:** Use timestamps for video summaries (keep mapping to original media) and highlight source snippets in the summary to reduce hallucination.

---

## Minimal MVP checklist
- OAuth connection to YouTube + fetch watch-later list.
- Download video audio, run ASR, produce a short (2–3 sentence) summary.
- Save summaries and basic metadata, present in a simple list UI.
- Add Medium/Substack fetch + article summarization.


---

If you want, I can: add a data model (Postgres schema), an API spec (OpenAPI), or a ready-to-run minimal repo scaffold (backend + simple frontend). Which would you like next?


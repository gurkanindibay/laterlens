# LaterLens Project Plan

This document outlines the development plan for LaterLens, prioritizing YouTube summarization, followed by Medium and Substack, with frontend and production tasks scheduled last.

## Phase 1: Core Infrastructure & YouTube Summarization (Local)

**Goal:** Establish the backend foundation and implement the end-to-end pipeline for summarizing YouTube videos locally.

### 1.1. Project Setup & Boilerplate
- [x] Initialize Git repository and project structure (monorepo or separate backend/frontend).
- [x] Set up backend environment (Python/FastAPI recommended for GenAI stack).
- [x] Configure environment variables management (`.env`).
- [x] Set up local PostgreSQL database with `pgvector` extension.

### 1.2. Database Schema & Models
- [x] Design database schema for `Items` (videos/articles), `Summaries`, `Chunks`, and `Users`.
- [x] Implement ORM models (e.g., SQLAlchemy or Prisma).
- [x] Create migration scripts.

### 1.3. YouTube Connector & Fetcher
- [x] Implement YouTube Data API client to fetch video metadata (title, duration, channel).
- [x] Implement "Watch Later" playlist ingestion (requires OAuth or manual playlist ID).
- [x] Integrate `yt-dlp` to download audio from video URLs.
- [x] Implement storage logic for raw audio files (local filesystem for dev).

### 1.4. Transcription Service (ASR)
- [x] Integrate OpenAI Whisper (local or API) for speech-to-text.
- [x] Implement audio chunking if audio exceeds Whisper limits.
- [x] Store transcripts in the database.

### 1.5. Summarization Pipeline (RAG)
- [x] Implement text chunking strategy (token-aware).
- [x] Set up Embedding generation (e.g., OpenAI Embeddings or local SentenceTransformers).
- [x] Implement Vector Store logic (storing embeddings in PGVector).
- [x] Develop LLM Summarization prompt templates (Short, Medium, Long).
- [x] Implement the Summarizer service using an LLM (e.g., OpenAI GPT-4o or local Llama).

### 1.6. Backend API (MVP)
- [x] Create API endpoint to submit a YouTube URL.
- [x] Create API endpoint to trigger processing (Fetch -> Transcribe -> Summarize).
- [x] Create API endpoint to retrieve summary and metadata.

---

## Phase 2: Medium Article Summarization (Local)

**Goal:** Extend the pipeline to handle text-based content from Medium.

### 2.1. Medium Fetcher
- [ ] Implement Medium content fetcher (using official API if available, or raw HTML fetching).
- [ ] Handle "Read Later" list ingestion (if possible via export or RSS).

### 2.2. HTML Preprocessing
- [ ] Implement HTML cleaning and text extraction (e.g., using `readability-lxml` or `BeautifulSoup`).
- [ ] Implement metadata extraction (author, publish date, tags).

### 2.3. Pipeline Integration
- [ ] Adapt the Chunking and Embedding steps to handle article text.
- [ ] Update Summarizer prompts to be content-agnostic or specific to articles.

---

## Phase 3: Substack Article Summarization (Local)

**Goal:** Extend the pipeline to handle Substack newsletters and posts.

### 3.1. Substack Fetcher
- [ ] Implement Substack fetcher (RSS feed parsing or URL scraping).
- [ ] Handle authentication for subscriber-only content (optional/advanced).

### 3.2. Pipeline Integration
- [ ] Reuse HTML Preprocessing logic from Phase 2.
- [ ] Verify and adjust extraction logic for Substack's specific DOM structure.

---

## Phase 4: Frontend Development (Local)

**Goal:** Build a user interface to interact with the system locally.

### 4.1. Frontend Setup
- [ ] Initialize React project (Next.js or Vite).
- [ ] Set up UI component library (e.g., Tailwind CSS, Shadcn UI).

### 4.2. Core Screens
- [ ] **Dashboard/List View:** Display processed items (YouTube, Medium, Substack) with status indicators.
- [ ] **Detail View:** Show the generated summary, highlights, and original metadata.
- [ ] **Add Content:** Input form to paste URLs manually.
- [ ] **Settings:** Configure API keys (locally) and preferences (summary length).

### 4.3. Integration
- [ ] Connect Frontend to Backend APIs.
- [ ] Implement basic error handling and loading states.

---

## Phase 5: Production Readiness & Deployment

**Goal:** Prepare the application for deployment and robust operation.

### 5.1. Infrastructure & DevOps
- [ ] Dockerize Backend (API + Workers).
- [ ] Dockerize Frontend.
- [ ] Create `docker-compose.yml` for full local stack orchestration.

### 5.2. Task Queue & Background Jobs
- [ ] Implement a proper task queue (e.g., Celery + Redis) for long-running tasks (transcription, summarization).
- [ ] Implement rate limiting and retries for external APIs.

### 5.3. Cloud Deployment
- [ ] Set up cloud database (managed Postgres).
- [ ] Configure object storage (S3) for media/assets.
- [ ] Deploy Backend and Frontend to hosting provider (e.g., Vercel, Render, AWS).
- [ ] Set up CI/CD pipelines (GitHub Actions).

### 5.4. Observability
- [ ] Add logging and error tracking (e.g., Sentry).
- [ ] Add basic monitoring for queue health and API latency.

<div align="center">

# 🤖 Research Agent

**Autonomous AI Research Assistant — 100% Local, Zero External APIs**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2%2B-1C3C3C?logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![Ollama](https://img.shields.io/badge/Ollama-local%20LLM-black)](https://ollama.com/)
[![Qdrant](https://img.shields.io/badge/Qdrant-embedded-DC244C?logo=qdrant&logoColor=white)](https://qdrant.tech/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

*An Agentic AI system that plans, searches, reads, synthesizes, and writes complete research reports — all running on your own machine with a local LLM.*

[Features](#-features) · [Architecture](#-architecture) · [Quick Start](#-quick-start) · [Usage](#-usage) · [API](#-api-reference) · [Roadmap](#-roadmap)

</div>

---

## 📖 Table of Contents

- [About](#-about)
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Reference](#-api-reference)
- [Project Structure](#-project-structure)
- [Troubleshooting](#-troubleshooting)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)
- [فارسی](#-فارسی)

---

## 🎯 About

**Research Agent** is a fully local, self-hosted agentic AI system inspired by Deep Research-style workflows. Given a research topic, it autonomously:

1. **Plans** — breaks the topic into 3–5 concrete sub-questions
2. **Queries** — generates precise search queries for each sub-question
3. **Searches** — queries arXiv, the web, and your local knowledge base in parallel
4. **Summarizes** — extracts 2–4 key claims per source
5. **Auto-indexes** — downloads arXiv PDFs and embeds them into vector memory
6. **Reflects** — identifies remaining information gaps
7. **Iterates** — searches again if gaps remain
8. **Writes** — produces a comprehensive Markdown report with citations
9. **Critiques** — fact-checks the report against collected evidence

Every step is **streamed live** to a modern Next.js UI over WebSocket. All processing — LLM inference, embeddings, vector storage, document parsing — happens on your machine. **No API keys, no cloud, no telemetry.**

---

## ✨ Features

### 🔍 Multi-Source Retrieval
- **arXiv** — official `arxiv` library with strict rate-limit compliance
- **Web** — DuckDuckGo search via `ddgs` (no API key required)
- **Web pages** — full-text extraction with `trafilatura`
- **Local memory** — semantic search over your own documents

### 🎯 Auto-Download arXiv PDFs
When the agent finds a relevant arXiv paper, it **automatically downloads the PDF, parses it, chunks it, embeds it, and stores it in Qdrant** — so future research on related topics has the full text at hand. Deduplicated, rate-limited, and configurable.

### 📚 Document Management
- Upload **PDF, DOCX, MD, TXT**
- Smart chunking (~900 chars with overlap)
- **Batched embeddings** (batch size 32) — handles 300+ page PDFs without timeouts
- Embedded Qdrant — no separate server needed
- Semantic search with cosine similarity

### 🧠 LangGraph Agent
- 7-node state machine: `plan → query → search → summarize → reflect → write → critic`
- Iterative loop with gap detection
- Checkpointing via `MemorySaver`
- Direct tool invocation (no flaky `bind_tools` with local LLMs)

### 🎨 Modern UI (Next.js 16)
- **RTL/Persian** support with `dir="rtl"`
- **Vazirmatn** font (Google Fonts)
- **Light & dark themes** via `next-themes`
- **Glass-morphism** design with subtle gradients
- **Animations** — fade-in-up, pulse-ring, shimmer, gradient-shift
- **Live WebSocket streaming** of every agent step
- **Rich timeline** with per-node details
- **Download** reports as `.md`, `.docx`, `.pdf`

### 📊 Research History
- Every run auto-saved to SQLite
- Browse, expand, and download past reports
- Delete entries
- Download buttons available both after a run **and** from history

### 📤 Export
- **Markdown** — instant, no processing
- **DOCX** — `python-docx` with proper headings, lists, bold/italic
- **PDF** — `xhtml2pdf` + `markdown` with **Persian font support** (`arabic-reshaper` + `python-bidi` for RTL)

### 🔗 Memory ↔ Research Integration
The agent's `search` step also queries Qdrant for relevant chunks from your uploaded documents and auto-downloaded papers — **prioritizing local sources over web results**. Memory hits appear with a purple badge in the timeline.

---

## 🏗 Architecture

```mermaid
flowchart TB
    subgraph UI["Frontend · Next.js 16 · RTL · Light/Dark"]
        direction LR
        P1["/ · Research Console"]
        P2["/history · Past Reports"]
        P3["/library · Documents & Search"]
    end

    subgraph API["Backend · FastAPI + uvicorn"]
        direction LR
        R1["/research/ws · WebSocket"]
        R2["/research/run · REST"]
        R3["/documents/*"]
        R4["/reports/export/{pdf,docx}"]
        R5["/history/*"]
    end

    subgraph AGENT["LangGraph Agent"]
        direction LR
        N1[plan] --> N2[query] --> N3[search] --> N4[summarize] --> N5[reflect]
        N5 -- gaps remain --> N3
        N5 -- done --> N6[write] --> N7[critic]
    end

    subgraph STORAGE["Storage Layer"]
        direction LR
        S1["Qdrant embedded"]
        S2["SQLite · history"]
        S3["Uploads + arXiv PDFs"]
        S4["Fonts · Vazirmatn"]
    end

    subgraph LLM["Local LLM · Ollama"]
        direction LR
        L1["qwen3:8b · chat"]
        L2["nomic-embed-text · embeddings"]
    end

    UI -- REST + WS --> API
    API --> AGENT
    AGENT --> STORAGE
    AGENT --> LLM
    N3 -. arXiv .-> EXT1[(arxiv.org)]
    N3 -. Web .-> EXT2[(DuckDuckGo)]
    N4 -. auto-download .-> EXT1
```

### Data Flow

```
User Topic
    │
    ▼
┌──────────────────────────────────────────────────────┐
│ 1. PLAN    — 3–5 sub-questions                       │
│ 2. QUERY   — 1–2 search queries per sub-question     │
│ 3. SEARCH  — parallel: Qdrant · arXiv · DuckDuckGo   │
│ 4. SUMMARY — 2–4 claims per source                   │
│              + auto-download arXiv PDFs → Qdrant     │
│ 5. REFLECT — detect gaps · loop or finish            │
│ 6. WRITE   — full Markdown report with citations     │
│ 7. CRITIC  — fact-check against evidence             │
└──────────────────────────────────────────────────────┘
    │
    ▼
Streamed to UI · Saved to SQLite · Exportable to .md/.docx/.pdf
```

---

## 🛠 Tech Stack

| Layer               | Technology                                             | Purpose                               |
| ------------------- | ------------------------------------------------------ | ------------------------------------- |
| **LLM Runtime**     | [Ollama](https://ollama.com)                           | Local model serving (GPU accelerated) |
| **Chat Model**      | `qwen3:8b` (or any)                                    | Planning, summarization, writing      |
| **Embeddings**      | `nomic-embed-text` (768d)                              | Vector representations                |
| **Agent**           | [LangGraph](https://langchain-ai.github.io/langgraph/) | State-machine orchestration           |
| **Vector DB**       | [Qdrant](https://qdrant.tech) (embedded)               | Local semantic memory                 |
| **History DB**      | SQLite                                                 | Research persistence                  |
| **Backend**         | FastAPI + uvicorn                                      | REST + WebSocket server               |
| **Frontend**        | Next.js 16 (App Router)                                | React UI with SSR                     |
| **Styling**         | Tailwind CSS 4                                         | Utility-first styling                 |
| **Fonts**           | Vazirmatn                                              | Persian UI + PDF                      |
| **PDF Parse**       | pymupdf                                                | Fast text extraction                  |
| **DOCX**            | python-docx                                            | Read + write Word docs                |
| **PDF Export**      | xhtml2pdf + markdown                                   | Report rendering                      |
| **Web Search**      | ddgs (DuckDuckGo)                                      | No-API-key search                     |
| **Academic Search** | arxiv                                                  | Rate-limited API client               |
| **Web Extract**     | trafilatura                                            | Article extraction                    |

---

## 📋 Prerequisites

- **Python 3.11+** (tested on 3.14)
- **Node.js 20+** (tested on 24)
- **Ollama** — [install](https://ollama.com/download)
- **GPU** (recommended) — 12 GB VRAM handles 8B models comfortably
- **Windows 10/11**, Linux, or macOS

### Pull models first

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
```

> **⚠️ If `ollama pull` times out with `TLS handshake timeout`**, set this environment variable then restart Ollama:
>
> ```powershell
> [Environment]::SetEnvironmentVariable("GODEBUG", "tlsmlkem=0", "User")
> ```

---

## 🚀 Quick Start

### 1. Clone & enter

```bash
git clone https://github.com/YOUR_USERNAME/research-agent.git
cd research-agent
```

### 2. Backend setup

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install fastapi "uvicorn[standard]" websockets `
    langgraph langchain-core langchain-ollama `
    qdrant-client ddgs arxiv trafilatura httpx `
    pydantic-settings python-dotenv python-multipart `
    pymupdf python-docx langchain-text-splitters `
    markdown xhtml2pdf arabic-reshaper python-bidi
```

### 3. Download Persian font for PDF export

```powershell
New-Item -ItemType Directory -Force -Path data\fonts | Out-Null
Invoke-WebRequest `
    -Uri "https://github.com/rastikerdar/vazirmatn/raw/master/fonts/ttf/Vazirmatn-Regular.ttf" `
    -OutFile "data\fonts\Vazirmatn-Regular.ttf"
```

### 4. Frontend setup

```powershell
cd ../frontend
npm install
```

### 5. Run

**Terminal 1 — backend:**
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 — frontend:**
```powershell
cd frontend
npm run dev
```

**Open** → [http://localhost:3001](http://localhost:3001)

---

## ⚙️ Configuration

Create `backend/.env`:

```env
# ─── Ollama ────────────────────────────────────────
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3:8b
EMBEDDING_MODEL=nomic-embed-text
LLM_TEMPERATURE=0.2
LLM_NUM_CTX=8192

# ─── Vector memory ─────────────────────────────────
QDRANT_PATH=../data/qdrant
QDRANT_COLLECTION=research_memory

# ─── Storage ───────────────────────────────────────
UPLOADS_DIR=../data/uploads
REPORTS_DIR=../data/reports
HISTORY_DB=../data/history.db

# ─── Agent ─────────────────────────────────────────
MAX_RESEARCH_LOOPS=4
MAX_SOURCES_PER_LOOP=6

# ─── Auto-download arXiv PDFs ──────────────────────
AUTO_DOWNLOAD_ARXIV=true
MAX_ARXIV_DOWNLOADS_PER_RESEARCH=2
```

---

## 📖 Usage

### Research a topic

1. Open **http://localhost:3001**
2. Type a topic (e.g., `retrieval augmented generation`)
3. Set **Max iterations** (1 = fast, 3–4 = deep)
4. Click **🚀 Start Research**
5. Watch the live timeline — each node appears as it runs
6. When done, download the report as `.md`, `.docx`, or `.pdf`

**In the backend log** you'll see auto-download activity:

```
[auto_arxiv] Indexed 2303.15105v1 (110 chunks, 82807 chars)
[auto_arxiv] Skipped 1706.03762 (already indexed)
```

### Upload documents

1. Go to **/library**
2. Click **Select file** → choose PDF / DOCX / MD / TXT
3. The document is parsed, chunked, embedded, and stored
4. Next research automatically uses it

### Semantic search

In **/library**, use the **Semantic Search** section:
- Query in natural language (e.g., `what is RAG?`)
- Results show score + source filename + snippet

### Browse history

1. Go to **/history**
2. Click any card to expand
3. Download as `.md`, `.docx`, `.pdf` — or delete

### Toggle theme

Bottom of sidebar → **🌙 Dark** / **☀️ Light**

---

## 🔌 API Reference

Full interactive docs at **http://127.0.0.1:8000/docs**

### Research

| Method | Endpoint        | Description                  |
| ------ | --------------- | ---------------------------- |
| `POST` | `/research/run` | Sync research (no streaming) |
| `WS`   | `/research/ws`  | Live streaming research      |

**WebSocket protocol:**
```json
// Client → Server
{ "topic": "retrieval augmented generation", "max_iterations": 2 }

// Server → Client (multiple messages)
{ "node": "plan", "payload": { "plan": ["...", "..."] } }
{ "node": "search", "payload": { "sources": [...] } }
{ "node": "complete", "payload": { "report": "...", "sources_count": 7 } }
```

### Documents

| Method | Endpoint                       | Description             |
| ------ | ------------------------------ | ----------------------- |
| `POST` | `/documents/upload`            | Upload file (multipart) |
| `GET`  | `/documents/search?q=&top_k=6` | Semantic search         |
| `GET`  | `/documents/list`              | List stored documents   |

### Reports

| Method | Endpoint               | Description                  |
| ------ | ---------------------- | ---------------------------- |
| `POST` | `/reports/export/pdf`  | Export to PDF (Persian-safe) |
| `POST` | `/reports/export/docx` | Export to DOCX               |

### History

| Method   | Endpoint        | Description         |
| -------- | --------------- | ------------------- |
| `GET`    | `/history`      | List all researches |
| `GET`    | `/history/{id}` | Get one research    |
| `DELETE` | `/history/{id}` | Delete a research   |

---

## 📁 Project Structure

```
research-agent/
├── backend/
│   ├── app/
│   │   ├── main.py                     # FastAPI app + routers
│   │   ├── config.py                   # Pydantic settings
│   │   ├── llm.py                      # Ollama ChatOllama wrappers
│   │   ├── agent/
│   │   │   ├── graph.py                # LangGraph compilation
│   │   │   ├── nodes.py                # 7 nodes + auto-download
│   │   │   ├── prompts.py              # All LLM prompts
│   │   │   └── state.py                # ResearchState TypedDict
│   │   ├── api/
│   │   │   ├── routes_research.py      # WS + REST research
│   │   │   ├── routes_documents.py     # Upload / search / list
│   │   │   ├── routes_reports.py       # PDF / DOCX export
│   │   │   └── routes_history.py       # History CRUD
│   │   ├── documents/
│   │   │   ├── parser.py               # PDF / DOCX / MD / TXT
│   │   │   ├── chunker.py              # Text splitting
│   │   │   ├── ingest.py               # Full ingest pipeline
│   │   │   └── arxiv_download.py       # Auto-download arXiv PDFs
│   │   ├── memory/
│   │   │   ├── embeddings.py           # Batched Ollama embeddings
│   │   │   ├── vector_store.py         # Qdrant embedded ops
│   │   │   └── history.py              # SQLite CRUD
│   │   ├── reports/
│   │   │   └── exporter.py             # Markdown → PDF/DOCX
│   │   └── tools/
│   │       ├── arxiv_search.py         # @tool search_arxiv
│   │       ├── web_search.py           # @tool search_web
│   │       ├── fetch_url.py            # @tool fetch_url
│   │       └── registry.py             # ALL_TOOLS
│   └── .env
│
├── frontend/
│   ├── app/
│   │   ├── layout.tsx                  # Root layout + Vazirmatn
│   │   ├── page.tsx                    # Research console
│   │   ├── globals.css                 # Theme + animations
│   │   ├── history/page.tsx            # History + downloads
│   │   └── library/page.tsx            # Library
│   ├── components/
│   │   ├── AppShell.tsx                # Sidebar + theme toggle
│   │   ├── ThemeProvider.tsx           # next-themes wrapper
│   │   └── research/
│   │       ├── AgentTimeline.tsx       # Live timeline
│   │       └── ReportViewer.tsx        # Report + downloads
│   ├── lib/api.ts                      # API client
│   └── package.json
│
├── data/
│   ├── qdrant/                         # Embedded vector store
│   ├── history.db                      # SQLite
│   ├── uploads/                        # Files + arXiv PDFs
│   ├── reports/                        # Saved reports
│   └── fonts/                          # Vazirmatn
│
└── README.md
```

---

## 🔧 Troubleshooting

### `ollama pull` → `TLS handshake timeout`

Set `GODEBUG=tlsmlkem=0` and restart Ollama (see [Prerequisites](#-prerequisites)).

### `No module named 'docx'` or `No module named 'httpx'`

The virtual environment isn't active. Run:
```powershell
.\.venv\Scripts\Activate.ps1
```
The prompt should show `(.venv)`. Then reinstall:
```powershell
pip install python-docx httpx
```

### `Storage folder ... is already accessed by another instance`

Qdrant embedded allows only **one** client at a time. Stop `uvicorn` before running standalone Python scripts that touch Qdrant.

### `Blocked cross-origin request to Next.js dev resource`

You're accessing via LAN IP. Either use `http://localhost:3001`, or add your IP to `next.config.ts`:
```ts
const nextConfig = {
  allowedDevOrigins: ["192.168.1.104"],
};
```

### PDF output shows boxes for Persian characters

The Vazirmatn font wasn't found. Download it to `backend/data/fonts/`:
```powershell
Invoke-WebRequest -Uri "https://github.com/rastikerdar/vazirmatn/raw/master/fonts/ttf/Vazirmatn-Regular.ttf" -OutFile "backend/data/fonts/Vazirmatn-Regular.ttf"
```

### PowerShell shows garbled Persian (mojibake)

This is a **display-only** issue in PowerShell 5.1 — the data in SQLite is valid UTF-8. Fix the console:
```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
```

### `WebSocket error — is the backend running on port 8000?`

Verify the backend is up:
```powershell
(Invoke-RestMethod -Uri "http://127.0.0.1:8000/health").status
```
If it fails, check the `uvicorn` terminal for tracebacks.

### `[WinError 10061] No connection could be made`

Ollama is not running. Start it:
```powershell
$env:GODEBUG = "tlsmlkem=0"
ollama serve
```
Or open the Ollama desktop app.

---

## 🗺 Roadmap

### 🎯 High priority
- [ ] Settings page — change model, thresholds, `max_loops` from UI
- [ ] Delete documents from Qdrant via `/library`
- [ ] Chat with an existing report (continue the conversation)
- [ ] Search & filter history (by topic, date, iterations)

### 🚀 Medium priority
- [ ] Export report as JSON (structured)
- [ ] Dashboard with stats (research count, sources, avg duration)
- [ ] Reranker for better search ordering
- [ ] Multi-model selection per research
- [ ] Docker Compose for one-command deploy

### 💡 Nice to have
- [ ] Agent graph visualization (tree/DAG view)
- [ ] Compare two researches side-by-side
- [ ] Topic tags & folders
- [ ] PDF annotation highlights
- [ ] Streaming PDF export with progress
- [ ] Support more academic sources (Semantic Scholar, PubMed)

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

**Before submitting:**
- Run `npm run lint` in `frontend/`
- Test your feature end-to-end with a fresh research
- Make sure no `data/` or `.env` files are committed

### Code style
- **Python:** PEP 8, type hints where reasonable, docstrings for public functions
- **TypeScript:** strict mode, functional components, named exports

---

## 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for more information.

---

## 🙏 Acknowledgments

- **[Ollama](https://ollama.com)** — for making local LLMs effortless
- **[Qdrant](https://qdrant.tech)** — for a fast, embeddable vector database
- **[LangGraph](https://langchain-ai.github.io/langgraph/)** — for clean state-machine orchestration
- **[arXiv](https://arxiv.org)** — for open access to research
- **[DuckDuckGo](https://duckduckgo.com)** — for privacy-respecting search
- **[Vazirmatn](https://github.com/rastikerdar/vazirmatn)** — beautiful Persian font
- **[FastAPI](https://fastapi.tiangolo.com)** & **[Next.js](https://nextjs.org)** — for an incredible developer experience

---

## 🇮🇷 فارسی

**Research Agent** یک دستیار تحقیق خودمختار Agentic AI است که **کاملاً روی سیستم محلی** شما اجرا می‌شود و هیچ وابستگی به API خارجی ندارد.

### قابلیت‌های کلیدی
- 🔍 جستجوی خودکار در **arXiv**، **وب**، و **حافظهٔ محلی**
- 📥 **دانلود خودکار PDF مقالات arXiv** و ذخیرهٔ دائمی در حافظه
- 📚 آپلود و پردازش **PDF/DOCX/MD/TXT** با پشتیبانی از فایل‌های ۳۰۰+ صفحه‌ای
- 🧠 گراف ایجنت ۷ گره‌ای با LangGraph (`plan → query → search → summarize → reflect → write → critic`)
- 🎨 رابط وب مدرن با **RTL کامل**، فونت **وزیر**، و **تم روشن/تاریک**
- 📊 تاریخچهٔ تحقیقات با قابلیت دانلود `.md` / `.docx` / `.pdf`
- 🔗 یکپارچگی کامل حافظهٔ برداری با گراف تحقیق

### نصب سریع

```powershell
# 1) مدل‌های Ollama
ollama pull qwen3:8b
ollama pull nomic-embed-text

# 2) Backend
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi "uvicorn[standard]" websockets langgraph langchain-core langchain-ollama qdrant-client ddgs arxiv trafilatura httpx pydantic-settings python-dotenv python-multipart pymupdf python-docx langchain-text-splitters markdown xhtml2pdf arabic-reshaper python-bidi

# 3) فونت وزیر
New-Item -ItemType Directory -Force -Path data\fonts | Out-Null
Invoke-WebRequest -Uri "https://github.com/rastikerdar/vazirmatn/raw/master/fonts/ttf/Vazirmatn-Regular.ttf" -OutFile "data\fonts\Vazirmatn-Regular.ttf"

# 4) اجرا
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# 5) در پنجرهٔ دوم: Frontend
cd ../frontend
npm install
npm run dev
```

سپس مرورگر: **http://localhost:3001**

---

<div align="center">

**Built with ❤️ for local, private, agentic AI research**

⭐ If this project helped you, consider starring it!

</div>
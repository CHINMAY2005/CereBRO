# 🧠 CereBro — AI-Powered Personalized Learning Companion

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-green?logo=fastapi)](https://fastapi.tiangolo.com)
[![Groq](https://img.shields.io/badge/Groq-Cloud%20LLM-orange)](https://groq.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Store-purple)](https://www.trychroma.com)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

CereBro is a **privacy-first, AI-powered personalized learning companion** that adapts to your knowledge level. Upload your study material, receive a personalized diagnostic quiz, and get a custom learning path with spaced-repetition flashcards — all powered by a local + cloud LLM backend.

---

## 🏗️ System Architecture

```mermaid
graph TB
    subgraph "Frontend (Next.js)"
        A["🌐 Hero — Upload / Subject Prompt"] --> B["💬 Tutor Chat (WebSocket)"]
        A --> C["🗂️ Study Tools Sidebar"]
        C --> D["📊 Progress Dashboard"]
        C --> E["🧩 Flashcard Review (FSRS)"]
        C --> F["🏔️ Learning Path"]
        C --> G["🔬 Diagnostic Quiz"]
    end

    subgraph "Backend (FastAPI)"
        B --> H["⚡ FastAPI — localhost:8000"]
        H --> I["📚 Academic Tutor LLM"]
        H --> J["🔍 RAG Engine (Hybrid Search)"]
        H --> K["🗃️ SQLite / SQLAlchemy DB"]
    end

    subgraph "LLM Layer"
        I --> L["☁️ Groq API (llama-3.3-70b)"]
        I --> M["🏠 Ollama (phi3:mini — offline)"]
    end

    subgraph "RAG Pipeline"
        J --> N["Vector Search (ChromaDB)"]
        J --> O["BM25 Keyword Search"]
        N --> P["Reciprocal Rank Fusion → FlashRank Reranker"]
        O --> P
    end
```

---

## ✨ Key Features

### 🎓 Adaptive Learning System
- **Diagnostic Quiz**: Bloom's Taxonomy-aligned questions assess your knowledge gaps before you begin
- **Personalized Learning Path**: Topics ordered by mastery score — focus on what needs work, skip what you know
- **FSRS Spaced Repetition**: Flashcards scheduled using the state-of-the-art Free Spaced Repetition Scheduler algorithm
- **Mastery Tracking**: Per-topic mastery scores updated from quiz results and tutor interactions

### 📚 Document-Driven Study (NotebookLM-style)
- Upload a **PDF, TXT, DOCX, or Markdown** file and instantly ground the AI to your material
- **Hybrid RAG**: Combines ChromaDB vector search + BM25 keyword matching via Reciprocal Rank Fusion
- **Neural Reranker**: FlashRank (ms-marco-TinyBERT) reranks retrieved chunks for precision
- **RAG Debug Panel**: Inspect retrieval scores, latency, and query rewrites beneath every AI response

### 🤖 Academic Tutor Persona
- CereBro is strictly scoped to **educational topics** — it will redirect off-topic queries back to studying
- Supports **analogies**, **concept breakdowns**, and **Socratic questioning** as teaching strategies
- Study-focused **system prompt** enforced across all interactions

### 📊 Progress & Parent Dashboard
- Visual mastery breakdown per topic with animated progress bars
- Study streak, total study time, topics mastered
- **Parent / Teacher view** for monitoring a student's progress

### 🔬 RAG Evaluation Pipeline
- Offline eval with **Precision@K**, **Recall@K**, **MRR**, **Keyword Hit Rate**, **Latency**

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Web Frontend** | Next.js 15, TypeScript, Tailwind CSS v4, Framer Motion |
| **Backend API** | FastAPI, WebSockets, Uvicorn |
| **Database** | SQLite + SQLAlchemy (student profiles, flashcards, sessions) |
| **Cloud LLM** | Groq (llama-3.3-70b-versatile) |
| **Local LLM** | Ollama (phi3:mini — offline fallback) |
| **Vector Store** | ChromaDB + nomic-embed-text embeddings |
| **Keyword Search** | rank-bm25 (BM25Okapi) |
| **Reranker** | FlashRank (ms-marco-TinyBERT-L-2-v2) |
| **Spaced Repetition** | FSRS algorithm (py-fsrs) |
| **Testing** | pytest |

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.10+**
2. **Node.js 18+**
3. **Ollama** (optional, for offline use) — [Download here](https://ollama.com/)
   ```bash
   ollama pull phi3:mini
   ollama pull nomic-embed-text
   ```

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd CereBro

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

# Install Python dependencies
pip install -r requirements.txt

# Install web UI dependencies
cd web-ui
npm install
cd ..
```

### Configuration

Create a `.env` file in the root directory:
```env
OLLAMA_MODEL=phi3:mini
OLLAMA_EMBED_MODEL=nomic-embed-text
GROQ_API_KEY=your_groq_api_key_here    # Get free at https://console.groq.com
GROQ_MODEL=llama-3.3-70b-versatile
```

### Running

```bash
# Terminal 1 — Start backend
venv\Scripts\activate
python -m uvicorn app.backend.main:app --host 0.0.0.0 --port 8000

# Terminal 2 — Start frontend
cd web-ui
npm run dev
```

Open **http://localhost:3000** in your browser.

> **One-click launch**: Double-click `launch.bat` to start the backend + frontend together.

---

## 📂 Project Structure

```
├── app/
│   ├── backend/          # FastAPI server + WebSocket chat endpoint
│   │   ├── main.py       # All API routes (chat, upload, quiz, flashcards, etc.)
│   │   ├── llm_client.py # Groq + Ollama dual backend client
│   │   ├── database.py   # SQLAlchemy models + session factory
│   │   ├── quiz_engine.py        # Diagnostic quiz generation (Bloom's Taxonomy)
│   │   ├── flashcard_engine.py   # FSRS-based spaced repetition
│   │   ├── learning_path_engine.py # Adaptive path from mastery scores
│   │   └── analogy_engine.py     # Personalized analogy generation
│   ├── ingestion/        # Document loaders + recursive chunker
│   ├── tools/            # Calculator, web search, query rewriter
│   └── vectorstore/      # ChromaDB wrapper + BM25 + hybrid search
├── web-ui/               # Next.js frontend
│   └── src/
│       ├── components/   # Sidebar, ChatArea, InputBar, Hero, Dashboard, etc.
│       └── hooks/        # WebSocket chat hook
├── eval/                 # RAG evaluation pipeline
├── tests/                # pytest test suite
├── documents/            # Uploaded study materials (RAG source)
├── chroma_db/            # ChromaDB vector store (auto-generated)
├── cerebro.db            # SQLite database (auto-generated)
├── launch.bat            # One-click startup script
└── install_startup.bat   # Add CereBro to Windows startup
```

---

## 🧪 Running Tests

```bash
python -m pytest tests/ -v
```

---

## 📊 Running RAG Evaluation

```bash
python -m eval.evaluate_rag --verbose
python -m eval.evaluate_rag --top_k 10 --rerank_top_k 5
```

---

## 🔒 Privacy & Security

- **Local-first**: All document storage and vector embeddings stay on your machine
- **Offline capable**: Full functionality via Ollama when internet is unavailable
- **No telemetry**: Zero data collection or external tracking

---

## 📜 License

MIT License — see [LICENSE](LICENSE) for details.

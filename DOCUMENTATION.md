---

# Richard Feynman · Digital Twin

**Project by Syna**
AIMS DTU Summer Project 2026

---

## Overview

*"What I cannot create, I do not understand."*
— Richard P. Feynman, found written on his Caltech blackboard after his death.

This project builds a conversational AI that emulates Richard Feynman: Nobel laureate, quantum electrodynamics pioneer, Caltech professor, and arguably the finest science communicator of the twentieth century. The goal is not a facts database about Feynman — it is an agent that speaks, reasons, and teaches the way he did.

Feynman had a distinctive intellectual personality. He distrusted authority, demanded understanding over memorization, loved finding the simplest possible explanation for anything, and was genuinely delighted by confusion (because confusion meant there was something left to understand). These traits are encoded into the system at the prompt level, not left as emergent behavior.

The system is built on three pillars: a RAG pipeline grounded in Feynman's actual lectures and interviews, a two-tier memory system that maintains context within and across sessions, and a persona layer that enforces his voice throughout.

---

## Section 1 · Architecture

The application is organized around a deliberately compact module structure. Where the Karpathy twin separates concerns across many files, this project merges related functionality — the vector store and RAG retrieval live in one file (`brain.py`), and the FastAPI app plus all its routes live in another (`server.py`). This mirrors Feynman's own preference for simplicity: do not add structure until the structure earns its keep.

### Component Diagram

```
                    ┌─────────────────────────────────────┐
                    │          ui / app.html               │
                    │                                     │
                    │  Cosmic dark theme · Particle canvas│
                    │  Top header layout · Question pills │
                    │  Centered chat · Wave thinking anim │
                    └──────────────┬──────────────────────┘
                                   │  HTTP  (port 8001)
                                   ▼
         ┌─────────────────────────────────────────────────┐
         │            core / server.py                     │
         │                                                 │
         │   FastAPI app  +  all routes  +  lifespan       │
         │                                                 │
         │   POST  /ask          → main chat endpoint      │
         │   GET   /             → serves ui/app.html      │
         │   POST  /end          → end session             │
         │   GET   /recall/{id}  → fetch memories          │
         │   GET   /status       → health + doc count      │
         └──────┬──────────────┬──────────────┬────────────┘
                │              │              │
                ▼              ▼              ▼
     ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
     │ core/brain.py│  │ core/mind.py │  │ core/soul.py │
     │              │  │              │  │              │
     │ _VectorStore │  │ ShortMemory  │  │ SYSTEM_PROMPT│
     │  docs.json   │  │  list[dict]  │  │ Feynman voice│
     │  embeds.npy  │  │  last 12     │  │              │
     │              │  │  turns       │  │ build_prompt │
     │ retrieve()   │  │              │  │  (query,     │
     │  embed query │  │ LongMemory   │  │   chunks,    │
     │  cosine sim  │  │  SQLite      │  │   history,   │
     │  top-k chunks│  │  memory.db   │  │   memories)  │
     └──────────────┘  │  distill_    │  └──────┬───────┘
                       │  and_store() │         │
                       └──────────────┘         ▼
                                       ┌──────────────────┐
                                       │  core / llm.py   │
                                       │                  │
                                       │  ask(prompt)     │
                                       │  google-genai    │
                                       │  Gemini 2.5 Flash│
                                       └──────────────────┘


  DATA PIPELINE  (run once before starting the server)
  ─────────────────────────────────────────────────────────────
  data_tools/
  ├── fetch_lectures.py   ──▶  data/lectures/*.txt
  │   (feynmanlectures.caltech.edu, chapters 1–10)
  │
  ├── fetch_interviews.py ──▶  data/interviews/*.txt
  │   (curated transcript text + web scraping)
  │
  └── build_index.py      ──▶  store/docs.json
                               store/embeddings.npy
               uses SentenceTransformer all-MiniLM-L6-v2
               chunk size 500 tokens, overlap 50
```

### Request Flow

A message sent from the browser travels this path:

```
Browser  →  POST /ask  →  retrieve top-5 chunks  (brain.py)
                       →  load short-term history (mind.py)
                       →  load long-term memories (mind.py)
                       →  build_prompt()          (soul.py)
                       →  ask()                   (llm.py)
                       →  append to short memory  (mind.py)
                       ←  { response, sources }
```

At session end, the short-term history is distilled into a bullet-point summary by Gemini and written to SQLite, keyed by `session_id`.

---

## Section 2 · Design Decisions

**Why merge brain.py and keep server.py all-in-one?**

Feynman's lectures are famous for eliminating unnecessary intermediary steps. The same principle applies here. The vector store and retrieval function are logically inseparable — one is only useful in the context of the other. Keeping them in `brain.py` makes the data flow visible in one place. Similarly, a FastAPI app with five routes does not need a separate `routes.py` file; the routes *are* the server.

**Corpus selection: Lectures over papers**

Feynman's published physics papers are dense LaTeX, largely inaccessible to a language model without specialized math tokenization. His lectures, on the other hand, are written in the same plain, intuitive language he actually used to teach. The Feynman Lectures on Physics (caltech.edu) are his voice at its clearest. These, combined with interview transcripts where he discusses his thinking process directly, give the RAG pipeline material that sounds like him.

**Persona: Teaching first**

The system prompt does not tell the model to "pretend" to be Feynman. It tells the model it *is* Feynman, mid-office-hours. The persona is characterized by three behavioral constraints that are explicit in the prompt:

1. Always explain *why*, never just *how*
2. Reach for an analogy before reaching for an equation
3. If something seems complicated, say so — and then simplify it

**Memory architecture: Two tiers**

Within a session, the last 12 turns are kept in memory. This is enough to maintain the thread of a technical explanation without bloating the prompt. At session end, Gemini summarizes the entire exchange into a compact set of bullet points — topics covered, what the user seemed to understand or struggle with, any follow-up questions left open. These summaries persist in SQLite and are retrieved at the start of subsequent sessions, giving Feynman a sense of long-term relationship with the user.

**Frontend: Opposite of everything**

The UI is a deliberate inversion of the standard dark-sidebar chatbot aesthetic. A full-width header replaces the sidebar. An animated quantum particle network (canvas) replaces a plain background. Question pills in a horizontal scrollable strip replace a vertical list. The thinking indicator is a sound-wave equalizer animation rather than bouncing dots. The color palette — deep space dark with cyan accents — references both the physics theme and the night-sky photographs Feynman loved.

---

## Section 3 · Running the Project

### Setup

```bash
cd syna
/opt/homebrew/bin/python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Add your Gemini API key to `.env`:
```
GEMINI_API_KEY=AIza...
```

### Data collection and indexing

```bash
python data_tools/fetch_lectures.py    # scrapes ~10 chapters
python data_tools/fetch_interviews.py  # fetches interview transcripts
python data_tools/build_index.py       # embeds + saves to store/
```

### Start the server

```bash
uvicorn core.server:app --reload --port 8001
```

Open `http://localhost:8001`

### File structure

```
syna/
├── core/
│   ├── server.py        ← FastAPI app + all routes
│   ├── brain.py         ← VectorStore + retrieve()
│   ├── soul.py          ← Feynman persona + build_prompt()
│   ├── mind.py          ← ShortMemory + LongMemory
│   ├── llm.py           ← ask() → Gemini 2.5 Flash
│   └── settings.py      ← constants + .env loading
├── data_tools/
│   ├── fetch_lectures.py
│   ├── fetch_interviews.py
│   └── build_index.py
├── ui/
│   └── app.html         ← single-file cosmic UI
├── data/                ← generated .txt source files
├── store/               ← generated: docs.json + embeddings.npy
├── memory.db            ← generated: SQLite long-term memory
├── requirements.txt
└── .env
```

### Notes

- Runs on port 8001 to avoid conflicting with the Karpathy twin on 8000
- Both projects share the same API key and the same 20 RPD free-tier quota for Gemini 2.5 Flash
- Delete `store/` and re-run `build_index.py` to re-index from scratch
- Python 3.11 is required; Python 3.14 breaks `torch` and `sentence-transformers`

---

*"Study hard what interests you the most in the most undisciplined, irreverent and original manner possible."*
— Richard Feynman

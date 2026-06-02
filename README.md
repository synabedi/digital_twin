# Feynman Digital Twin

A RAG-powered digital twin of Richard Feynman built on his physics lectures and curated interviews. Uses Gemini 2.0 Flash for generation.

## Setup

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```


```
GEMINI_API_KEY=AIza...
```

## Data collection

```bash
python data_tools/fetch_lectures.py
python data_tools/fetch_interviews.py
```

## Index

```bash
python data_tools/build_index.py
```

## Run

```bash
uvicorn core.server:app --reload --port 8000
```


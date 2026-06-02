from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager

from core.settings import UI_FILE
from core.brain import retrieve, doc_count
from core.mind import ShortMemory, LongMemory
from core.soul import build_prompt
from core.llm import ask


_short: dict[str, ShortMemory] = {}
_long  = LongMemory()


def _sm(sid: str) -> ShortMemory:
    if sid not in _short:
        _short[sid] = ShortMemory()
    return _short[sid]


@asynccontextmanager
async def lifespan(app: FastAPI):
    n = doc_count()
    if n == 0:
        print("WARNING: store is empty — run data_tools/build_index.py first.")
    else:
        print(f"Ready — {n} chunks in store.")
    yield


app = FastAPI(title="Feynman Digital Twin", lifespan=lifespan)


class AskRequest(BaseModel):
    message:    str
    session_id: str


class EndRequest(BaseModel):
    session_id: str


@app.get("/")
def index():
    return FileResponse(UI_FILE)


@app.post("/ask")
def ask_feynman(req: AskRequest):
    sm     = _sm(req.session_id)
    chunks = retrieve(req.message)
    notes  = _long.fetch(req.session_id)
    prompt = build_prompt(req.message, chunks, sm.recent(), notes)
    reply  = ask(prompt)
    sm.push("user", req.message)
    sm.push("assistant", reply)
    return {"response": reply, "sources": list({c["source"] for c in chunks})}


@app.post("/end")
def end_session(req: EndRequest):
    sm = _sm(req.session_id)
    _long.distill_and_store(req.session_id, sm.recent(), ask)
    sm.wipe()
    _short.pop(req.session_id, None)
    return {"status": "ok"}


@app.get("/recall/{session_id}")
def recall(session_id: str):
    return {"session_id": session_id, "memories": _long.fetch(session_id)}


@app.get("/status")
def status():
    return {"status": "ok", "docs_loaded": doc_count()}

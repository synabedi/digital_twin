import sqlite3
from datetime import datetime
from core.settings import DB_PATH


class ShortMemory:
    def __init__(self):
        self._turns: list[dict] = []

    def push(self, role: str, content: str):
        self._turns.append({"role": role, "content": content})

    def recent(self) -> list[dict]:
        return self._turns[-12:]

    def wipe(self):
        self._turns = []


class LongMemory:
    def __init__(self):
        self._setup()

    def _conn(self):
        return sqlite3.connect(DB_PATH)

    def _setup(self):
        with self._conn() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS recall (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                recorded   TEXT NOT NULL,
                note       TEXT NOT NULL
            )""")
            c.commit()

    def store(self, session_id: str, note: str):
        with self._conn() as c:
            c.execute("INSERT INTO recall (session_id, recorded, note) VALUES (?,?,?)",
                      (session_id, datetime.utcnow().isoformat(), note))
            c.commit()

    def fetch(self, session_id: str) -> list[str]:
        with self._conn() as c:
            rows = c.execute("SELECT note FROM recall WHERE session_id=? ORDER BY id",
                             (session_id,)).fetchall()
        return [r[0] for r in rows]

    def distill_and_store(self, session_id: str, history: list[dict], llm_fn):
        if not history:
            return
        text = "\n".join(f"{t['role'].capitalize()}: {t['content']}" for t in history)
        prompt = (
            "Read this conversation and write 3-5 concise facts worth remembering "
            "about what this person is curious about or working on. "
            "Return a numbered list only.\n\n" + text
        )
        note = llm_fn(prompt)
        self.store(session_id, note)

"""SQLite persistence layer for FAIRUS ULTIMATE SUITE."""
from pathlib import Path
import json, sqlite3
from datetime import datetime

DATA_DIR = Path(__file__).resolve().parent / "data"
DB_PATH = DATA_DIR / "fairus.db"

def _connect():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=15)
    con.execute("PRAGMA journal_mode=WAL")
    return con

def init_db():
    with _connect() as con:
        con.execute("CREATE TABLE IF NOT EXISTS app_state (state_key TEXT PRIMARY KEY, state_json TEXT NOT NULL, updated_at TEXT NOT NULL)")

def load_state():
    init_db()
    with _connect() as con:
        rows = con.execute("SELECT state_key,state_json FROM app_state").fetchall()
    result = {}
    for key, raw in rows:
        try: result[key] = json.loads(raw)
        except (TypeError, json.JSONDecodeError): pass
    return result

def save_state(state):
    init_db(); stamp = datetime.now().isoformat(timespec="seconds")
    rows = [(str(k), json.dumps(v, ensure_ascii=False, default=str), stamp) for k,v in state.items()]
    with _connect() as con:
        con.executemany("INSERT INTO app_state(state_key,state_json,updated_at) VALUES(?,?,?) ON CONFLICT(state_key) DO UPDATE SET state_json=excluded.state_json,updated_at=excluded.updated_at", rows)

def export_state():
    return {"format":"fairus-state-v1", "exported_at":datetime.now().isoformat(), "state":load_state()}

def import_state(payload):
    if not isinstance(payload,dict) or payload.get("format") != "fairus-state-v1": raise ValueError("Format backup tidak dikenali.")
    state=payload.get("state")
    if not isinstance(state,dict): raise ValueError("Isi backup tidak valid.")
    allowed={"points","quiz_done","history","notes","tasks","favorites","recent","flashcards","achievements","settings","daily_streak","last_study_date","quiz_best","quiz_combo","quiz_best_combo","quiz_question_started","quiz_time_limit","chat_history"}
    clean={k:v for k,v in state.items() if k in allowed}
    save_state(clean)
    return len(clean)

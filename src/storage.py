# src/storage.py
import json, os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

DATA_FILE = os.getenv("DATA_FILE", "data/sample_candidates.json")
SQLITE_FILE = os.getenv("SQLITE_FILE", "data/candidates.db")
USE_SQLITE = os.getenv("USE_SQLITE", "false").lower() == "true"
ANONYMIZE = os.getenv("ANONYMIZE", "true").lower() == "true"

Path(os.path.dirname(DATA_FILE)).mkdir(parents=True, exist_ok=True)

def _anonymize(candidate):
    c = candidate.copy()
    if ANONYMIZE:
        c.pop("email", None)
        c.pop("phone", None)
    c["saved_at"] = datetime.utcnow().isoformat()
    return c

def save_candidate_record(candidate):
    rec = _anonymize(candidate)
    data = []
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = []
    data.append(rec)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return True

# Optional SQLite using SQLAlchemy
def save_candidate_sqlite(candidate):
    if not USE_SQLITE:
        raise RuntimeError("SQLite persistence not enabled (set USE_SQLITE=true in .env).")
    from sqlalchemy import create_engine, Table, Column, Integer, String, MetaData, Text
    engine = create_engine(f"sqlite:///{SQLITE_FILE}", echo=False, future=True)
    meta = MetaData()
    cand_table = Table(
        "candidates", meta,
        Column("id", Integer, primary_key=True),
        Column("name", String),
        Column("email", String),
        Column("phone", String),
        Column("position", String),
        Column("experience", String),
        Column("tech_stack", Text),
        Column("resume", Text),
        Column("saved_at", String)
    )
    meta.create_all(engine)
    ins = cand_table.insert().values(
        name=candidate.get("name"),
        email=candidate.get("email"),
        phone=candidate.get("phone"),
        position=candidate.get("desired_position"),
        experience=str(candidate.get("experience")),
        tech_stack=",".join(candidate.get("tech_stack", [])),
        resume=candidate.get("resume_summary"),
        saved_at=str(datetime.utcnow().isoformat())
    )
    with engine.connect() as conn:
        conn.execute(ins)
        conn.commit()
    return True

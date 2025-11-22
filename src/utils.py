# src/utils.py
import json
from pathlib import Path

def load_json(path):
    p = Path(path)
    if not p.exists():
        return {}
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def list_to_text(lines):
    if isinstance(lines, str):
        return lines
    return " ".join([str(l) for l in lines if l])

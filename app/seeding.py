# app/seeding.py
# optional: seed sample candidates and question bank
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

sample = [
    {
        "name": "Sample Candidate",
        "email": "anon@example.com",
        "phone": "000-000-0000",
        "experience": "2",
        "location": "Remote",
        "desired_position": "Backend Engineer",
        "tech_stack": ["Python", "Django", "PostgreSQL"]
    }
]

with open(DATA / "sample_candidates.json", "w") as f:
    json.dump(sample, f, indent=2)

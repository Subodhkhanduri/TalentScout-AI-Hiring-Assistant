# src/question_generator.py
import json
from pathlib import Path
from typing import List, Dict

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_PATH = ROOT / "prompts" / "question_templates.json"

def load_templates():
    try:
        with open(TEMPLATES_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

TEMPLATES = load_templates()

def _template_questions(tech: str, per_tech=4):
    key = tech.lower()
    if key in TEMPLATES:
        return TEMPLATES[key][:per_tech]
    # fallback generic questions
    generic = [
        f"Explain your experience with {tech}.",
        f"Describe a project where you used {tech} to solve a real problem.",
        f"What are common pitfalls when using {tech} in production?",
        f"Give a coding/design question involving {tech}."
    ]
    return generic[:per_tech]

def generate_questions_for_stack(tech_list: List[str], llm=None, per_tech: int = 4) -> Dict[str, List[str]]:
    result = {}
    for tech in tech_list:
        tech = tech.strip()
        qs = _template_questions(tech, per_tech)
        # if templates are short and llm available, try LLM to supplement
        if llm is not None and (len(qs) < per_tech or not qs):
            try:
                gen = llm.generate_questions_via_llm(tech, count=per_tech)
                if gen:
                    qs = gen
            except Exception:
                pass
        # ensure uniqueness
        qs = list(dict.fromkeys(qs))[:per_tech]
        result[tech] = qs
    return result

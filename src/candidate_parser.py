# src/candidate_parser.py
import re
from typing import List

EMAIL_RE = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
PHONE_RE = re.compile(r"(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}")

def parse_field_from_text(field: str, text: str):
    text = text.strip()
    if field == "name":
        # accept the text if length >= 2 characters and contains letters
        if len(text) >= 2 and any(c.isalpha() for c in text):
            return " ".join([t.capitalize() for t in text.split() if t])
        return None
    if field == "email":
        m = EMAIL_RE.search(text)
        return m.group(0) if m else None
    if field == "phone":
        m = PHONE_RE.search(text)
        return m.group(0) if m else None
    if field == "experience":
        low = text.lower()
        if low in ("entry","junior","jr","mid","senior","sr"):
            mapping = {"jr":"entry","junior":"entry","sr":"senior"}
            return mapping.get(low, low)
        m = re.search(r"(\d+)\s*(years|year|yrs|y)", text.lower())
        if m:
            return m.group(1)
        # accept numeric strings like "1" or "2"
        if text.isdigit():
            return text
        return None
    if field == "tech_stack":
        # split by commas or 'and'
        parts = [p.strip() for p in re.split(r",| and |;", text) if p.strip()]
        cleaned = [p.title() for p in parts]
        return cleaned
    return text

# tests/test_candidate_parser.py
from src.candidate_parser import parse_candidate_from_messages

def test_parse_email_phone_stack():
    messages = [
        "Hi, my email is alice@example.com and phone is 555-123-4567.",
        "I have 4 years experience. Tech stack: Python, Django, SQL."
    ]
    parsed = parse_candidate_from_messages(messages)
    assert parsed["email"] == "alice@example.com"
    assert parsed["phone"] is not None
    assert "Python" in parsed["tech_stack"]
    assert parsed["experience"] == "4"

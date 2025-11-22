# tests/test_question_generator.py
from src.question_generator import generate_questions_for_stack

def test_generate_basic():
    techs = ["Python", "Django"]
    res = generate_questions_for_stack(techs, llm=None, per_tech=3)
    assert "Python" in res and "Django" in res
    assert len(res["Python"]) == 3
    assert len(res["Django"]) == 3

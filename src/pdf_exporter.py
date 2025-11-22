# src/pdf_exporter.py
from fpdf import FPDF
from pathlib import Path
import os
from datetime import datetime

OUT_DIR = Path("data")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def export_candidate_pdf(candidate: dict) -> str:
    name = candidate.get("name", "candidate").replace(" ", "_")
    filename = OUT_DIR / f"{name}_summary_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.pdf"

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Candidate Summary & Interview", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", size=12)
    def add_kv(k, v):
        pdf.set_font("Arial", "B", 12)
        pdf.cell(40, 8, f"{k}: ", ln=False)
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 8, str(v) if v else "-")

    add_kv("Name", candidate.get("name"))
    add_kv("Email", candidate.get("email"))
    add_kv("Phone", candidate.get("phone"))
    add_kv("Position", candidate.get("desired_position"))
    add_kv("Experience", candidate.get("experience"))
    add_kv("Tech Stack", ", ".join(candidate.get("tech_stack", [])))
    pdf.ln(4)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Resume Summary:", ln=True)
    pdf.set_font("Arial", size=11)
    pdf.multi_cell(0, 7, candidate.get("resume_summary", "-"))

    pdf.ln(6)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Generated Questions and Candidate Answers:", ln=True)
    pdf.set_font("Arial", size=11)
    pdf.ln(2)

    qa_list = candidate.get("qa", [])
    if not qa_list:
        pdf.multi_cell(0, 6, "No interview answers recorded.")
    else:
        for i, qa in enumerate(qa_list, 1):
            pdf.set_font("Arial", "B", 11)
            qstr = f"{i}. [{qa.get('tech')}] {qa.get('question')}"
            pdf.multi_cell(0, 6, qstr)
            pdf.set_font("Arial", size=11)
            ans = qa.get("answer") or "-"
            # indent answer
            pdf.multi_cell(0, 6, f"   Answer: {ans}")
            pdf.ln(1)

    pdf.output(str(filename))
    return str(filename)

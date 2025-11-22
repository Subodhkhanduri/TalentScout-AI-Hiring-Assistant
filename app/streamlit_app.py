# app/streamlit_app.py
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
from dotenv import load_dotenv
load_dotenv()

from conversation_state import ConversationState
from src.candidate_parser import parse_field_from_text
from src.llm_client import LLMClient
from src.question_generator import generate_questions_for_stack
from src.storage import save_candidate_record, save_candidate_sqlite
from src.pdf_exporter import export_candidate_pdf

# local path to uploaded assignment brief (kept for graders)
ASSIGNMENT_BRIEF_PATH = "/mnt/data/AI_ML Intern Assignment - Google Docs.pdf"

st.set_page_config(page_title="TalentScout — Hiring Assistant", layout="centered")
st.title("TalentScout — Hiring Assistant")
st.markdown("A deterministic hiring assistant to collect candidate info and conduct a short technical interview.")

# Initialize
if "state" not in st.session_state:
    st.session_state.state = ConversationState()

state = st.session_state.state
llm = LLMClient()

# Sidebar progress
with st.sidebar:
    st.header("Progress")
    for s, done in state.progress_items():
        if done:
            st.markdown(f"✅ {s}")
        else:
            st.markdown(f"⬜ {s}")
    st.markdown("---")
    if st.button("Restart Conversation"):
        state.reset()
        st.rerun()
    st.markdown("---")
    st.markdown(f"[Assignment brief]({ASSIGNMENT_BRIEF_PATH})")

# helper input (non-empty label for accessibility)
def step_input(prompt, placeholder="Type here...", key=None):
    st.write(prompt)
    return st.text_input(
        label=" ",
        placeholder=placeholder,
        key=key or state.current,
        label_visibility="collapsed"
    )

# Flow
if state.current == state.STATES["WELCOME"]:
    st.write("Welcome! I'm here to collect candidate details and run a short technical interview.")
    if st.button("Start"):
        state.next()
        st.rerun()

elif state.current == state.STATES["ASK_NAME"]:
    user = step_input("Please enter the candidate's full name (First Last):", "e.g., Subodh Khanduri")
    if user:
        name = parse_field_from_text("name", user)
        if name:
            state.candidate["name"] = name
            state.next()
            st.rerun()
        else:
            st.info("Please enter a valid name.")

elif state.current == state.STATES["ASK_EMAIL"]:
    user = step_input(f"What is {state.candidate.get('name', 'the candidate')}'s email address?")
    if user:
        email = parse_field_from_text("email", user)
        if email:
            state.candidate["email"] = email
            state.next()
            st.rerun()
        else:
            st.info("Please enter a valid email address.")

elif state.current == state.STATES["ASK_PHONE"]:
    user = step_input("Phone number (optional). Type 'skip' to leave blank.")
    if user:
        if user.strip().lower() == "skip":
            state.candidate["phone"] = ""
            state.next()
            st.rerun()
        else:
            phone = parse_field_from_text("phone", user)
            if phone:
                state.candidate["phone"] = phone
                state.next()
                st.rerun()
            else:
                st.info("Please enter a valid phone number or 'skip'.")

elif state.current == state.STATES["ASK_POSITION"]:
    user = step_input("What is the candidate's desired position? (e.g., Data Scientist)")
    if user:
        state.candidate["desired_position"] = user.strip().title()
        state.next()
        st.rerun()

elif state.current == state.STATES["ASK_EXPERIENCE"]:
    user = step_input("What level of experience does the candidate have? (entry / mid / senior OR numeric years)")
    if user:
        exp = parse_field_from_text("experience", user)
        state.candidate["experience"] = exp or user
        state.next()
        st.rerun()

elif state.current == state.STATES["ASK_TECHSTACK"]:
    user = step_input("List the candidate's tech stack (comma-separated). Example: Python, pandas, PyTorch, SQL")
    if user:
        techs = parse_field_from_text("tech_stack", user)
        state.candidate["tech_stack"] = techs
        state.next()
        st.rerun()

elif state.current == state.STATES["ASK_RESUME_SUMMARY"]:
    user = st.text_area("Paste a brief resume summary or write 1–3 lines about projects / internships:", key="resume")
    if st.button("Submit summary"):
        state.candidate["resume_summary"] = user.strip()
        state.next()
        st.rerun()

elif state.current == state.STATES["GENERATE_QUESTIONS"]:
    st.write("Generating tailored technical questions for the candidate's tech stack...")
    techs = state.candidate.get("tech_stack", [])
    questions = generate_questions_for_stack(techs, llm=llm, per_tech=4)
    state.candidate["generated_questions"] = questions
    state.next()
    st.rerun()

elif state.current == state.STATES["SUMMARY"]:
    st.header("Candidate Summary")
    cand = state.candidate
    st.markdown(f"**Name:** {cand.get('name','')}")
    st.markdown(f"**Email:** {cand.get('email','')}")
    st.markdown(f"**Phone:** {cand.get('phone','')}")
    st.markdown(f"**Desired Position:** {cand.get('desired_position','')}")
    st.markdown(f"**Experience:** {cand.get('experience','')}")
    st.markdown(f"**Tech Stack:** {', '.join(cand.get('tech_stack',[]))}")
    st.markdown("**Resume summary:**")
    st.write(cand.get("resume_summary",""))
    st.write("Is the summary correct? Proceed with the interview (questions will be asked one by one).")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Yes — proceed with questions"):
            # start interview
            state.start_interview()
            st.rerun()
    with col2:
        if st.button("No — edit details"):
            # send user back to name step to edit; user can step forward again
            state.goto(state.STATES["ASK_NAME"])
            st.rerun()

elif state.current == state.STATES["ASK_QUESTION"]:
    # show current question and accept answer
    qinfo = state.current_question()
    if qinfo:
        tech, qtext = qinfo
        st.subheader(f"Question {state._q_index + 1} of {len(state._question_order)}")
        st.markdown(f"**({tech})** {qtext}")
        answer = st.text_area("Your answer:", key=f"answer_{state._q_index}")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Submit answer"):
                state.record_answer_and_next(answer.strip())
                # if interview complete, run saving logic below via rerun
                st.rerun()
        with col2:
            if st.button("Skip question"):
                state.record_answer_and_next("")
                st.rerun()
    else:
        st.info("No question found. Returning to summary.")
        state.goto(state.STATES["SUMMARY"])
        st.rerun()

elif state.current == state.STATES["INTERVIEW_COMPLETE"]:
    st.success("Thank you for taking the interview. We will get back to you in 2–3 days.")
    # Save candidate record (anonymize if set)
    save_candidate_record(state.candidate)
    # attempt sqlite save if enabled
    try:
        save_candidate_sqlite(state.candidate)
    except Exception:
        pass
    # export PDF with Q&A
    pdf_path = export_candidate_pdf(state.candidate)
    with open(pdf_path, "rb") as f:
        st.download_button("Download interview summary PDF (includes Q&A)", f, file_name=os.path.basename(pdf_path))
    if st.button("Finish / Reset"):
        state.reset()
        st.rerun()

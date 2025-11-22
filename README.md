# TalentScout — AI Hiring Assistant

A deterministic AI-driven hiring assistant that collects candidate information, conducts a short technical interview, and generates a recruiter-ready PDF report (including Q&A).
Designed for hiring automation and HR workflow enhancement.

| Feature                       | Status | Details                                                      |
| ----------------------------- | :----: | ------------------------------------------------------------ |
| Guided Candidate Onboarding   |    ✅   | Name, Email, Phone, Position, Experience, Tech Stack, Resume |
| State Machine Controlled Flow |    ✅   | Zero conversational loops, highly deterministic              |
| AI-Driven Technical Questions |    ⚡   | Groq Llama 3 powered (fallback to rule-based templates)      |
| One-by-One Interview          |   🎤   | Candidate answers in real time                               |
| Automated Q&A Storage         |   📌   | Full answer log for evaluation                               |
| Professional PDF Export       |   📝   | Summary + Q&A included                                       |
| Progress Tracking UI          |   📊   | Live status indicators                                       |
| Optional SQLite Storage       |   💾   | Enable via `.env`                                            |
| Privacy Mode                  |   🔒   | Optional anonymization in PDFs                               |

🛠️ Tech Stack

🐍 Python

🎈 Streamlit — front-end UI

🧠 Groq API (Llama models for question enhancement)

📄 fpdf2 — PDF generation

🗄️ JSON / SQLite — candidate storage

🔄 Deterministic State Machine — controlled conversation flow

📂 Project Structure

TalentScout/
│
├── app/
│   └── streamlit_app.py
├── src/
│   ├── llm_client.py
│   ├── candidate_parser.py
│   ├── question_generator.py
│   ├── storage.py
│   └── pdf_exporter.py
├── prompts/
│   └── question_templates.json
├── data/
│   └── sample_candidates.json
├── conversation_state.py
├── requirements.txt
├── .env.example
└── README.md

⚙️ Installation

git clone https://github.com/SubodhKhanduri/TalentScout-AI-Hiring-Assistant.git
cd TalentScout
python -m venv venv
venv\Scripts\activate               # For Windows
pip install -r requirements.txt

Create a .env file:
GROQ_API_KEY=your_groq_key_here
USE_SQLITE=false
DATA_FILE=data/sample_candidates.json
SQLITE_FILE=data/candidates.db
ANONYMIZE=true

▶️ Run the Application
streamlit run app/streamlit_app.py

🧩 How It Works

1️⃣ Candidate enters personal & technical info
2️⃣ AI generates domain-specific technical questions
3️⃣ Questions asked one-by-one like a real interview
4️⃣ Candidate answers logged
5️⃣ System generates:

✔ Recruiter Summary
✔ Technical Q&A
✔ Auto-Generated PDF
✔ Optional DB save

📑 PDF Output Example

The exported PDF includes:

• Contact details

• Desired role & experience

• Tech stack

• Resume summary

• Full Q&A transcript

Perfect for HR screening and recruitment workflows!


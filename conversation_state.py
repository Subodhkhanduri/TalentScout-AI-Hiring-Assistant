# conversation_state.py
class ConversationState:
    STATES = {
        "WELCOME": "WELCOME",
        "ASK_NAME": "ASK_NAME",
        "ASK_EMAIL": "ASK_EMAIL",
        "ASK_PHONE": "ASK_PHONE",
        "ASK_POSITION": "ASK_POSITION",
        "ASK_EXPERIENCE": "ASK_EXPERIENCE",
        "ASK_TECHSTACK": "ASK_TECHSTACK",
        "ASK_RESUME_SUMMARY": "ASK_RESUME_SUMMARY",
        "GENERATE_QUESTIONS": "GENERATE_QUESTIONS",
        "SUMMARY": "SUMMARY",
        "ASK_QUESTION": "ASK_QUESTION",
        "INTERVIEW_COMPLETE": "INTERVIEW_COMPLETE"
    }

    ORDER = [
        "WELCOME",
        "ASK_NAME",
        "ASK_EMAIL",
        "ASK_PHONE",
        "ASK_POSITION",
        "ASK_EXPERIENCE",
        "ASK_TECHSTACK",
        "ASK_RESUME_SUMMARY",
        "GENERATE_QUESTIONS",
        "SUMMARY"
    ]

    def __init__(self):
        self.current = self.STATES["WELCOME"]
        self.candidate = {
            "name": "",
            "email": "",
            "phone": "",
            "desired_position": "",
            "experience": "",
            "tech_stack": [],
            "resume_summary": "",
            "generated_questions": {},  # dict tech -> list[str]
            "qa": []  # list of {"question": "...", "answer": "..."}
        }
        # interview pointers
        self._question_order = []  # flat list of (tech, question_text)
        self._q_index = 0

    def next(self):
        # move through ORDER only (used during data collection)
        if self.current in self.ORDER:
            idx = self.ORDER.index(self.current)
            if idx + 1 < len(self.ORDER):
                self.current = self.ORDER[idx + 1]

    def goto(self, state_key: str):
        if state_key in self.STATES.values():
            self.current = state_key

    def start_interview(self):
        """
        Build flat question list and start asking from index 0.
        """
        # flatten generated_questions into list of (tech, qtext)
        self._question_order = []
        for tech, qs in self.candidate.get("generated_questions", {}).items():
            for q in qs:
                self._question_order.append((tech, q))
        self._q_index = 0
        if self._question_order:
            self.current = self.STATES["ASK_QUESTION"]
        else:
            # nothing to ask → mark complete
            self.current = self.STATES["INTERVIEW_COMPLETE"]

    def current_question(self):
        if 0 <= self._q_index < len(self._question_order):
            return self._question_order[self._q_index]
        return None

    def record_answer_and_next(self, answer: str):
        q = self.current_question()
        if q:
            tech, qtext = q
            self.candidate.setdefault("qa", []).append({
                "tech": tech,
                "question": qtext,
                "answer": answer
            })
        self._q_index += 1
        if self._q_index >= len(self._question_order):
            self.current = self.STATES["INTERVIEW_COMPLETE"]
        else:
            self.current = self.STATES["ASK_QUESTION"]

    def reset(self):
        self.__init__()

    def progress_items(self):
        items = [
            ("Welcome", self.current != self.STATES["WELCOME"]),
            ("Name", bool(self.candidate.get("name"))),
            ("Email", bool(self.candidate.get("email"))),
            ("Phone", bool(self.candidate.get("phone"))),
            ("Desired Position", bool(self.candidate.get("desired_position"))),
            ("Experience", bool(self.candidate.get("experience"))),
            ("Tech Stack", bool(self.candidate.get("tech_stack"))),
            ("Resume Summary", bool(self.candidate.get("resume_summary"))),
            ("Question Generation", bool(self.candidate.get("generated_questions"))),
            ("Question Interview", bool(self.candidate.get("qa")))
        ]
        return items

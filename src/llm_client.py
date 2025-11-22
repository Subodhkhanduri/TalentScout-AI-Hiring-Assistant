# src/llm_client.py

import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


class LLMClient:
    """
    Groq-based LLM client using LLaMA 3.1 models.
    """

    def __init__(self):
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY missing in .env")
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = "llama-3.1-8b-instant"  # VALID GROQ MODEL

    def ask(self, prompt: str, max_tokens: int = 300, temperature: float = 0.2) -> str:
        """
        Sends a chat request to Groq LLaMA.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a concise hiring assistant."},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )

            # IMPORTANT: Groq message structure uses `.content`, not indexing
            return response.choices[0].message.content.strip()

        except Exception as e:
            return f"Assistant error (Groq): {str(e)}"

    def generate_questions_via_llm(self, tech: str, count: int = 4) -> list:
        """
        Ask Groq to generate interview questions.
        """
        prompt = (
            f"Generate {count} concise technical interview questions for {tech}. "
            "Include at least one coding or design question."
        )

        raw = self.ask(prompt)

        # On error → fallback
        if raw.startswith("Assistant error"):
            return [
                f"What is your experience with {tech}?",
                f"Explain an architecture you built with {tech}.",
                f"What common mistakes should engineers avoid when using {tech}?",
                f"Describe a bug you fixed using {tech}.",
            ][:count]

        # Clean lines
        lines = [l.strip() for l in raw.split("\n") if l.strip()]
        cleaned = [l.lstrip("0123456789.)- ") for l in lines]

        return cleaned[:count]

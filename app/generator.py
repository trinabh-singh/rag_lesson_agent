from .llm import chat
from .prompts import GENERATOR_SYSTEM


def generate_lesson(topic: str, reference: str, memory_feedback: str, previous_feedback: str = "") -> str:
    user = f"""
Topic: {topic}

Reference facts:
{reference}

{memory_feedback}

Feedback from the immediately previous rejected attempt:
{previous_feedback or 'None. This is the first attempt.'}

Create the improved lesson now.
"""
    return chat(GENERATOR_SYSTEM, user, temperature=0.3).strip()

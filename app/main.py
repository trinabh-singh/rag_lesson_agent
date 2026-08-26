import argparse
import json
from pathlib import Path

from .evaluator import evaluate
from .generator import generate_lesson
from .memory import Memory


MAX_RETRIES = 2
REFERENCE_PATH = Path("data/reference_rag.md")
OUTPUT_DIR = Path("outputs")


def inject_demo_error(lesson: str) -> str:
    marker = "## What is RAG?"
    bad = "\n\n> **Demo error:** RAG trains the language model every time a user asks a question.\n"
    if marker in lesson:
        return lesson.replace(marker, marker + bad, 1)
    return bad + lesson


def run(topic: str, demo_error: bool = False) -> None:
    reference = REFERENCE_PATH.read_text(encoding="utf-8")
    memory = Memory()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rejection_log = []
    previous_feedback = ""

    for attempt in range(1, MAX_RETRIES + 2):
        lesson = generate_lesson(topic, reference, memory.feedback_for_prompt(), previous_feedback)

        if demo_error and attempt == 1:
            lesson = inject_demo_error(lesson)
            rejection_log.append({
                "attempt": attempt,
                "stage": "demo_mutation",
                "result": "FAIL",
                "feedback": ["Injected a deliberate false statement for the evaluator demo."],
            })

        checks, feedback = evaluate(lesson, reference)
        passed = all(c.passed for c in checks)
        record = {
            "attempt": attempt,
            "result": "PASS" if passed else "FAIL",
            "checks": [{"name": c.name, "status": "PASS" if c.passed else "FAIL", "reason": c.reason} for c in checks],
            "feedback": feedback,
        }
        rejection_log.append(record)

        if passed:
            (OUTPUT_DIR / "final_lesson.md").write_text(lesson, encoding="utf-8")
            (OUTPUT_DIR / "rejection_log.json").write_text(json.dumps(rejection_log, indent=2, ensure_ascii=False), encoding="utf-8")
            memory.record_acceptance(topic, attempt)
            print(f"PASS: lesson shipped on attempt {attempt}")
            print(f"Final lesson: {OUTPUT_DIR / 'final_lesson.md'}")
            print(f"Rejection log: {OUTPUT_DIR / 'rejection_log.json'}")
            return

        for item in feedback:
            check, _, reason = item.partition(": ")
            memory.record_failure(check, reason, attempt)
        previous_feedback = "\n".join(feedback)

        if attempt > MAX_RETRIES:
            break

    (OUTPUT_DIR / "rejection_log.json").write_text(json.dumps(rejection_log, indent=2, ensure_ascii=False), encoding="utf-8")
    raise RuntimeError(f"Lesson did not pass after {MAX_RETRIES} retries. See {OUTPUT_DIR / 'rejection_log.json'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", default="Introduction to RAG")
    parser.add_argument("--demo-error", action="store_true")
    args = parser.parse_args()
    run(args.topic, args.demo_error)

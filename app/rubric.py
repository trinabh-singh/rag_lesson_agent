from dataclasses import dataclass
from typing import Any


@dataclass
class Check:
    name: str
    passed: bool
    reason: str


CHECKS = [
    "accuracy_and_grounding",
    "beginner_friendly_language",
    "teaches_by_example",
    "no_unexplained_jargon",
    "key_point_coverage",
    "coherent_teaching_flow",
]


def _has_rag_definition(text: str) -> bool:
    """
    Check whether the lesson explicitly explains what RAG is.

    We intentionally do not require one exact sentence because
    different valid beginner explanations can use different wording.
    """

    has_rag = "rag" in text

    has_full_name = (
        "retrieval-augmented generation" in text
        or "retrieval augmented generation" in text
    )

    has_retrieval_language = any(
        word in text
        for word in [
            "retrieve",
            "retrieves",
            "retrieving",
            "retrieval",
            "finds information",
            "find useful information",
            "fetch information",
        ]
    )

    has_generation_language = any(
        word in text
        for word in [
            "generate",
            "generates",
            "generating",
            "generation",
            "create an answer",
            "creates an answer",
        ]
    )

    # Strongest case:
    # RAG + its full name.
    if has_rag and has_full_name:
        return True

    # Also accept a clear conceptual explanation:
    # RAG + retrieval + generation.
    if has_rag and has_retrieval_language and has_generation_language:
        return True

    return False


def deterministic_checks(lesson: str, reference: str) -> list[Check]:
    text = lesson.lower()
    checks: list[Check] = []

    # ---------------------------------------------------------
    # 1. KEY POINT COVERAGE
    # ---------------------------------------------------------

    missing = []

    if not _has_rag_definition(text):
        missing.append("what RAG is")

    if "retriev" not in text:
        missing.append("retrieval")

    if "context" not in text:
        missing.append("context")

    if not any(
        word in text
        for word in ["generat", "create an answer", "creates an answer"]
    ):
        missing.append("generation")

    if "example" not in text:
        missing.append("example")

    if not any(
        word in text
        for word in [
            "limitation",
            "does not guarantee",
            "not always correct",
        ]
    ):
        missing.append("limitations")

    checks.append(
        Check(
            "key_point_coverage",
            not missing,
            (
                "Missing required concepts: " + ", ".join(missing)
                if missing
                else "Required concepts are present."
            ),
        )
    )

    # ---------------------------------------------------------
    # 2. BASIC TEACHING STRUCTURE
    # ---------------------------------------------------------

    has_enough_content = len(lesson.split()) >= 250

    has_structure = any(
        marker in text
        for marker in [
            "##",
            "what is",
            "why",
            "how it works",
        ]
    )

    coherent = has_enough_content and has_structure

    checks.append(
        Check(
            "coherent_teaching_flow",
            coherent,
            (
                "Lesson is too short or lacks a clear teaching structure."
                if not coherent
                else "Basic teaching structure is present."
            ),
        )
    )

    # ---------------------------------------------------------
    # 3. BASIC ACCURACY CHECK
    # ---------------------------------------------------------

    obvious_bad_claim = (
        "rag is the same as fine-tuning" in text
        or "rag trains the model" in text
    )

    checks.append(
        Check(
            "accuracy_and_grounding",
            not obvious_bad_claim,
            (
                "Detected an obvious false/conflicting RAG claim."
                if obvious_bad_claim
                else "No obvious deterministic grounding failure detected."
            ),
        )
    )

    return checks


def merge_llm_checks(result: dict[str, Any]) -> list[Check]:
    checks = []

    for item in result.get("checks", []):
        name = item.get("name", "unknown")
        status = str(item.get("status", "FAIL")).upper()

        checks.append(
            Check(
                name,
                status == "PASS",
                item.get("reason", "No reason provided."),
            )
        )

    return checks
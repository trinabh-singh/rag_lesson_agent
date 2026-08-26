from .llm import chat_json
from .prompts import EVALUATOR_SYSTEM
from .rubric import Check, deterministic_checks, merge_llm_checks


def evaluate(lesson: str, reference: str) -> tuple[list[Check], list[str]]:
    deterministic = deterministic_checks(lesson, reference)
    result = chat_json(
        EVALUATOR_SYSTEM,
        f"REFERENCE FACTS:\n{reference}\n\nLESSON TO EVALUATE:\n{lesson}",
    )
    llm_checks = merge_llm_checks(result)

    # LLM checks override duplicate deterministic names only when deterministic has a failure.
    merged: dict[str, Check] = {c.name: c for c in llm_checks}
    for c in deterministic:
        if c.name not in merged or not c.passed:
            merged[c.name] = c

    final_checks = [merged[name] for name in [
        "accuracy_and_grounding", "beginner_friendly_language", "teaches_by_example",
        "no_unexplained_jargon", "key_point_coverage", "coherent_teaching_flow"
    ]]
    feedback = [f"{c.name}: {c.reason}" for c in final_checks if not c.passed]
    return final_checks, feedback

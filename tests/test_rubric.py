from app.rubric import deterministic_checks

REFERENCE = """RAG stands for Retrieval-Augmented Generation. Retrieval finds relevant information, context is supplied to a language model, and generation produces an answer. RAG is not the same as fine-tuning."""


def test_false_fine_tuning_claim_fails_accuracy():
    lesson = "RAG is the same as fine-tuning. RAG trains the model."
    checks = deterministic_checks(lesson, REFERENCE)
    accuracy = next(c for c in checks if c.name == "accuracy_and_grounding")
    assert not accuracy.passed


def test_required_concepts_are_detected():
    lesson = """
    ## What is RAG?
    Retrieval-Augmented Generation uses retrieval, context and generation.
    ## Example
    Here is an example.
    ## How it works
    Retrieval finds information and generation uses it.
    ## Limitations
    RAG does not guarantee correct answers.
    """
    checks = deterministic_checks(lesson, REFERENCE)
    coverage = next(c for c in checks if c.name == "key_point_coverage")
    assert coverage.passed

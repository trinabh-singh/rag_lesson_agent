# Self-Evaluating Lesson Content Generator

A small agentic GenAI system that generates a beginner lesson on **Introduction to RAG**, evaluates it with hard pass/fail checks, and regenerates it when it fails.

## What this demonstrates

- Generate → Evaluate → Regenerate loop
- Hard pass/fail rubric with no partial credit
- Grounding against a small reference knowledge base
- Structured LLM evaluation using JSON
- Deterministic safety/quality checks alongside the LLM judge
- Rejection log showing what failed and what changed
- Persistent memory of previous failures and accepted lessons
- Self-evolving prompts: recurring failure patterns are fed into later runs
- Maximum of 2 retries, so the workflow always terminates
- Deliberate-error demo mode for the Loom walkthrough

## Architecture

```text
                    ┌────────────────────┐
                    │      User topic     │
                    └──────────┬─────────┘
                               ↓
                    ┌────────────────────┐
                    │ Memory / feedback  │
                    │ previous failures  │
                    └──────────┬─────────┘
                               ↓
                    ┌────────────────────┐
                    │ Lesson Generator   │
                    └──────────┬─────────┘
                               ↓
                    ┌────────────────────┐
                    │ Quality Evaluator  │
                    │ LLM + deterministic│
                    │ checks             │
                    └──────────┬─────────┘
                         PASS  │  FAIL
                          ↓    │
                   ┌────────┐  │ feedback
                   │ SHIP   │  └──────────────┐
                   └───┬────┘                 ↓
                       ↓              ┌────────────────┐
                 save memory          │ Regenerate     │
                                      │ max 2 retries  │
                                      └───────┬────────┘
                                              └──→ Evaluate
```

## Rubric

Every check is binary: **PASS or FAIL**.

1. **Accuracy & grounding** — claims agree with the reference facts.
2. **Beginner-friendly language** — suitable for a learner with limited English vocabulary.
3. **Examples** — includes a concrete question/document example showing retrieval before generation.
4. **No unexplained jargon** — important technical terms are explained in simple language.
5. **Key coverage** — explains what RAG is, why it matters, the basic pipeline, retrieval, context, generation, and limitations.
6. **Coherent flow** — moves from simple idea → example → how it works → why useful → limitations → recap.

A lesson ships only when **all six checks pass**.

## Setup

Python 3.10+

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Set an API endpoint and key. The client uses an OpenAI-compatible chat-completions endpoint, so it can work with a compatible hosted model/provider.

```bash
# Windows PowerShell
$env:LLM_API_KEY="your-key"
$env:LLM_MODEL="your-model"

# macOS/Linux
export LLM_API_KEY="your-key"
export LLM_MODEL="your-model"
```

Optional:

```bash
export LLM_BASE_URL="https://api.openai.com/v1"
```

## Run

Normal run:

```bash
python -m app.main --topic "Introduction to RAG"
```

Force a deliberate factual error for the evaluator demo:

```bash
python -m app.main --topic "Introduction to RAG" --demo-error
```

The system writes:

- `outputs/final_lesson.md` — only the final passing lesson
- `outputs/rejection_log.json` — every failed attempt, failed checks, feedback, and changes
- `data/memory.json` — persistent learning memory

## Why two kinds of checks?

An LLM is useful for judging teaching quality, but it should not be the only guardrail. The evaluator therefore combines:

- **Deterministic checks:** required concepts, required sections, obvious unsupported/demo error detection.
- **LLM rubric checks:** language level, examples, jargon explanations, flow, and factual grounding.

This is a deliberate trade-off: deterministic checks are cheap and repeatable, while an LLM judge handles qualities that are difficult to express with simple rules.

## Memory / self-evolution

`data/memory.json` stores:

- failed rubric patterns
- feedback from failed evaluations
- accepted lesson summaries

On later runs, the generator receives the most relevant historical failure patterns. This turns repeated evaluation failures into prompt improvements rather than throwing feedback away after one run.

For production, this JSON store could be replaced with Postgres, Redis, or a vector database. The interface would remain the same.

## Deliberate-error demo

`--demo-error` mutates the first generated lesson by inserting a false statement. This makes the Loom demo deterministic: the evaluator should reject the lesson, show the factual failure, and trigger regeneration.

The rejection log records the mutation and the evaluator's feedback, which makes the generate → evaluate → regenerate loop visible.

## Suggested Loom flow (15–20 min)

1. 1–2 min: explain the problem and target learner.
2. 3 min: show architecture and rubric.
3. 4–5 min: run `--demo-error`.
4. 3–4 min: open the evaluator JSON and rejection log.
5. 3 min: show the regenerated passing lesson.
6. 2 min: explain memory/self-evolution and trade-offs.
7. 1 min: discuss production improvements.

## Production improvements

- Add a human-review queue for repeated failures.
- Version prompts and rubrics so changes are auditable.
- Add model/version metadata to every evaluation.
- Add automated regression tests for known bad lessons.
- Use a larger, curated source corpus and retrieval rather than a single reference file.
- Track evaluator agreement with human reviewers.
- Add cost/latency budgets and model fallbacks.
- Store evaluation traces in an observability platform.

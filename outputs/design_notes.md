# Design Notes

## 1. Problem framing

The target is not a chatbot that produces one lesson. The target is a quality-controlled content system. Therefore the central design is a closed loop: generate, judge, use feedback, regenerate, and ship only after all hard checks pass.

## 2. Why an LLM evaluator?

Some properties are difficult to measure with simple rules. For example, a lesson can contain all required words but still be confusing to a beginner. An LLM judge is useful for language simplicity, examples, jargon explanations, and teaching flow.

## 3. Why deterministic checks too?

Using only an LLM judge creates another failure point: the judge itself can miss obvious problems. Deterministic checks provide cheap and repeatable guardrails for required concepts and known bad claims.

## 4. Why hard pass/fail?

The job description asks the system to decide whether content is good enough to ship. A binary gate makes the release decision explicit: every required checkpoint must pass.

## 5. Why only two retries?

Unlimited regeneration can waste money and hide a broken prompt. Two retries create a bounded system. If content still fails, it should go to a human-review queue in production.

## 6. Memory design

The memory store keeps recurring failure patterns and accepted runs. Future generation prompts receive recent failure patterns. This is intentionally simple for a take-home assessment. A production implementation could move this state to a database and add prompt/rubric versioning.

## 7. Self-evolution

Self-evolution here means learning from previous evaluation failures. If the evaluator repeatedly flags unexplained jargon, that pattern becomes part of the next generator's constraints. It does not mean the system silently changes its own code or rubric.

## 8. Main trade-off

The design chooses a small, understandable Python system over a large framework. LangGraph or n8n could provide orchestration, but the core state machine is easier to inspect and test in plain Python. The same nodes can later be moved into LangGraph.

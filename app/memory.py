import json
from pathlib import Path
from typing import Any


class Memory:
    def __init__(self, path: str = "data/memory.json"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.save({"failure_patterns": [], "accepted_runs": []})

    def load(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self, data: dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def feedback_for_prompt(self, limit: int = 5) -> str:
        data = self.load()
        patterns = data.get("failure_patterns", [])[-limit:]
        if not patterns:
            return "No previous failure patterns are available."
        lines = []
        for item in patterns:
            lines.append(f"- {item.get('check')}: {item.get('reason')}")
        return "Previous failure patterns to avoid:\n" + "\n".join(lines)

    def record_failure(self, check: str, reason: str, attempt: int) -> None:
        data = self.load()
        data.setdefault("failure_patterns", []).append({
            "check": check,
            "reason": reason,
            "attempt": attempt,
        })
        data["failure_patterns"] = data["failure_patterns"][-50:]
        self.save(data)

    def record_acceptance(self, topic: str, attempt: int) -> None:
        data = self.load()
        data.setdefault("accepted_runs", []).append({"topic": topic, "attempt": attempt})
        data["accepted_runs"] = data["accepted_runs"][-20:]
        self.save(data)

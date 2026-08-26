import json
import os
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()


class LLMError(RuntimeError):
    pass


def chat(system: str, user: str, temperature: float = 0.2) -> str:
    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("LLM_MODEL")
    if not api_key or not model:
        raise LLMError("Set LLM_API_KEY and LLM_MODEL before running.")

    url = f"{base_url}/chat/completions"
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=120,
    )
    if response.status_code >= 400:
        raise LLMError(f"LLM request failed ({response.status_code}): {response.text[:500]}")
    data: dict[str, Any] = response.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise LLMError(f"Unexpected LLM response: {json.dumps(data)[:800]}") from exc


def chat_json(system: str, user: str) -> dict[str, Any]:
    text = chat(system, user, temperature=0.0).strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise LLMError(f"Evaluator did not return valid JSON: {text[:1000]}") from exc

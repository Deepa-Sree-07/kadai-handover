"""Optional AI layer. Provider abstraction: add a class + register it in PROVIDERS.

Nothing here is required: with no key configured get_provider() returns None and the app
uses the offline rule-based extractor / answerer. Keys live only in backend env vars.
"""
import json
import os
import re
import urllib.request

NOT_FOUND = "I couldn't find that information in the shop's saved handovers."

EXTRACT_SYSTEM = (
    "You organise a small Indian shop's shift-handover notes (English, Tamil or mixed). Return ONLY JSON: "
    '{"items":[{"kind":"commitment|task|delivery|instruction|followup|note","title":str,"detail":str,'
    '"customer":str|null,"item":str|null,"quantity":str|null,"due_date":"YYYY-MM-DD"|null,'
    '"priority":"low|medium|high","delayed":bool,"status":"pending|done|collected|received"}]}. '
    "Use only facts present in the text; never invent names, quantities or dates. Today is {today}."
)
ANSWER_SYSTEM = (
    "You answer questions for a shop worker using ONLY the RECORDS provided. Never invent information. "
    f'If the records do not contain the answer, reply exactly: {NOT_FOUND} '
    "Reply in the language of the question, in plain sentences under 80 words, suitable for reading aloud."
)


class AIProvider:
    name = "base"

    def __init__(self, key: str, model: str, base_url: str = ""):
        self.key, self.model, self.base_url = key, model, base_url

    def _chat(self, system: str, user: str) -> str:  # pragma: no cover - network
        raise NotImplementedError

    def extract(self, text: str, today: str) -> list[dict]:
        raw = self._chat(EXTRACT_SYSTEM.replace("{today}", today), text)
        m = re.search(r"\{.*\}", raw, re.S)
        return json.loads(m.group(0) if m else raw)["items"]

    def answer(self, question: str, records: str) -> str:
        return self._chat(ANSWER_SYSTEM, f"RECORDS:\n{records}\n\nQUESTION: {question}").strip()


def _post(url: str, headers: dict, body: dict) -> dict:  # pragma: no cover - network
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


class OpenAICompatible(AIProvider):
    """OpenAI, or any server with the /chat/completions API (Groq, Together, Ollama, ...)."""
    name = "openai"

    def _chat(self, system, user):  # pragma: no cover - network
        base = (self.base_url or "https://api.openai.com/v1").rstrip("/")
        data = _post(f"{base}/chat/completions", {"Authorization": f"Bearer {self.key}"},
                     {"model": self.model, "temperature": 0,
                      "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
        return data["choices"][0]["message"]["content"]


class AnthropicProvider(AIProvider):
    name = "anthropic"

    def _chat(self, system, user):  # pragma: no cover - network
        data = _post((self.base_url or "https://api.anthropic.com") + "/v1/messages",
                     {"x-api-key": self.key, "anthropic-version": "2023-06-01"},
                     {"model": self.model, "max_tokens": 1000, "system": system,
                      "messages": [{"role": "user", "content": user}]})
        return "".join(b.get("text", "") for b in data["content"])


PROVIDERS = {"openai": (OpenAICompatible, "gpt-4o-mini"), "anthropic": (AnthropicProvider, "claude-haiku-5-5")}


def get_provider() -> AIProvider | None:
    name = os.getenv("AI_PROVIDER", "").lower().strip()
    key = os.getenv("AI_API_KEY", "").strip()
    if name not in PROVIDERS or not key:
        return None
    cls, default_model = PROVIDERS[name]
    return cls(key, os.getenv("AI_MODEL", "").strip() or default_model, os.getenv("AI_BASE_URL", "").strip())

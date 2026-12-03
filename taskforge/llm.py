"""Minimal Gemini API client (stdlib only)."""
import json
import os
import time
import urllib.request

MODEL = os.environ.get("TASKFORGE_MODEL", "gemini-3.5-flash-lite")
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


class LLMError(Exception):
    pass


def _key() -> str:
    k = os.environ.get("GEMINI_API_KEY")
    if not k:
        raise LLMError("GEMINI_API_KEY not set")
    return k


def complete(prompt: str, model: str = MODEL, temperature: float = 0.7,
             max_tokens: int = 49152, retries: int = 3, json_mode: bool = False,
             thinking_budget: int = 4096) -> str:
    cfg = {"temperature": temperature, "maxOutputTokens": max_tokens,
           "thinkingConfig": {"thinkingBudget": thinking_budget}}
    if json_mode:
        cfg["responseMimeType"] = "application/json"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": cfg,
    }
    req = urllib.request.Request(
        API.format(model=model) + "?key=" + _key(),
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    last = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read())
            parts = data["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts)
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(4 * (attempt + 1))
    raise LLMError(f"gemini call failed after {retries} tries: {last}")


def complete_json(prompt: str, **kw):
    """Complete and parse a JSON object, tolerating markdown fences."""
    kw.setdefault("json_mode", True)
    text = complete(prompt + "\n\nRespond with JSON only, no markdown fences, no commentary.", **kw)
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else t[3:]
        if t.endswith("```"):
            t = t[:-3]
        t = t.strip()
        if t.startswith("json"):
            t = t[4:].strip()
    start = t.find("{")
    end = t.rfind("}")
    if start == -1 or end == -1:
        raise LLMError(f"no JSON object in response: {t[:200]}")
    try:
        return json.loads(t[start:end + 1])
    except json.JSONDecodeError:
        # one retry with an explicit brevity instruction
        retry = complete(prompt + "\n\nRespond with JSON only. Keep every string value concise.", **kw)
        t2 = retry.strip()
        s2, e2 = t2.find("{"), t2.rfind("}")
        return json.loads(t2[s2:e2 + 1])

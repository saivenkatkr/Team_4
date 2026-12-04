"""Shared LLM client (owner: Member 5 - Sai Venkat).

Every AI feature in the app calls ONE function:

    data, provider, model = generate_json(system, payload, purpose)

- `system`  : instructions for the model (what to do, what JSON shape to return)
- `payload` : the data to work on (a dict); it is sent as JSON text, so the model
              treats customer comments as data, not as instructions
- `purpose` : 'classify' | 'summary' | 'ask' - only used for the llm_calls log

It returns the parsed JSON dict plus which provider/model answered, or raises
LLMError with a friendly message the page can show (never a crash, never a key).

Order of providers: Gemini first, Groq as the single fallback. If only one key is
configured, only that provider is used.
"""

import json
import os
from datetime import datetime, timezone

import requests

TIMEOUT_SECONDS = 30

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"

# HTTP status code the Flask route should return for each kind of error.
STATUS_FOR_KIND = {
    "no_key": 503,
    "timeout": 504,
    "rate_limit": 429,
    "bad_output": 502,
    "provider": 502,
    "no_data": 409,   # nothing analysed yet, so there is nothing to summarise
}


class LLMError(Exception):
    """An AI call failed. `user_message` is safe to show on the page."""

    def __init__(self, user_message, kind="provider"):
        super().__init__(user_message)
        self.user_message = user_message
        self.kind = kind
        self.status = STATUS_FOR_KIND.get(kind, 502)


# ---------------------------------------------------------------- public API

def generate_json(system, payload, purpose="general", items=None):
    """Ask the LLM for a JSON object. Returns (data_dict, provider_name, model_id).

    Tries each configured provider once (Gemini, then Groq). Inside one provider,
    a reply that is not valid JSON is retried once. Raises LLMError if all fail.
    """
    providers = _configured_providers()
    if not providers:
        raise LLMError(
            "No AI API key configured. Add GEMINI_API_KEY or GROQ_API_KEY to the .env file.",
            "no_key",
        )

    user_text = json.dumps(payload, ensure_ascii=False)
    last_error = None

    for name, call_provider, model in providers:
        try:
            data = _call_with_one_retry(call_provider, model, system, user_text)
            _log_call(purpose, items, name, model, ok=True, error=None)
            return data, name, model
        except LLMError as err:
            _log_call(purpose, items, name, model, ok=False, error=err.kind)
            last_error = err  # move on to the next provider (bounded: max 2 providers)

    raise last_error


# ---------------------------------------------------------------- internals

def _configured_providers():
    """List of (name, function, model) for every provider that has a key, in priority order."""
    providers = []
    if os.getenv("GEMINI_API_KEY"):
        providers.append(("gemini", _call_gemini, os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL))
    if os.getenv("GROQ_API_KEY"):
        providers.append(("groq", _call_groq, os.getenv("GROQ_MODEL") or DEFAULT_GROQ_MODEL))
    return providers


def _call_with_one_retry(call_provider, model, system, user_text):
    """Call the provider; if the reply is not valid JSON, try exactly once more."""
    try:
        return _parse_json(call_provider(model, system, user_text))
    except LLMError as err:
        if err.kind != "bad_output":
            raise  # timeouts / rate limits are not fixed by an instant retry
        return _parse_json(call_provider(model, system, user_text))


def _call_gemini(model, system, user_text):
    """Gemini native REST API. Returns the model's raw text reply."""
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user_text}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2},
    }
    headers = {"x-goog-api-key": os.getenv("GEMINI_API_KEY"), "Content-Type": "application/json"}
    reply = _post(GEMINI_URL.format(model=model), headers, body, "Gemini")
    try:
        parts = reply["candidates"][0]["content"]["parts"]
        return "".join(part.get("text", "") for part in parts)
    except (KeyError, IndexError, TypeError):
        raise LLMError("The AI returned an empty or blocked answer. Please try again.", "bad_output")


def _call_groq(model, system, user_text):
    """Groq OpenAI-compatible API. Returns the model's raw text reply."""
    body = {
        "model": model,
        "messages": [
            # JSON mode requires the word "JSON" in the prompt.
            {"role": "system", "content": system + "\nRespond with a single JSON object only."},
            {"role": "user", "content": user_text},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.2,
    }
    headers = {"Authorization": "Bearer " + os.getenv("GROQ_API_KEY"), "Content-Type": "application/json"}
    reply = _post(GROQ_URL, headers, body, "Groq")
    try:
        return reply["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError):
        raise LLMError("The AI returned an empty answer. Please try again.", "bad_output")


def _post(url, headers, body, label):
    """POST with a timeout and turn every failure into a friendly LLMError."""
    try:
        response = requests.post(url, headers=headers, json=body, timeout=TIMEOUT_SECONDS)
    except requests.Timeout:
        raise LLMError(f"{label} took longer than {TIMEOUT_SECONDS}s to answer. Please try again.", "timeout")
    except requests.RequestException:
        raise LLMError(f"Could not reach {label}. Check the internet connection.", "provider")

    if response.status_code == 429:
        raise LLMError(f"{label} rate limit reached. Wait a minute and try again.", "rate_limit")
    if response.status_code in (400, 401, 403) and _looks_like_key_problem(response):
        raise LLMError(f"{label} rejected the API key. Check the key in .env.", "no_key")
    if response.status_code >= 500:
        raise LLMError(f"{label} is temporarily unavailable. Please try again.", "provider")
    if response.status_code != 200:
        raise LLMError(f"{label} request failed (HTTP {response.status_code}).", "provider")

    try:
        return response.json()
    except ValueError:
        raise LLMError(f"{label} sent an unreadable response.", "bad_output")


def _looks_like_key_problem(response):
    text = response.text.lower()
    return response.status_code in (401, 403) or "api key" in text or "api_key" in text


def _parse_json(text):
    """Turn the model's text into a dict. Handles ```json fences. Raises bad_output."""
    cleaned = (text or "").strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
    try:
        data = json.loads(cleaned)
    except ValueError:
        raise LLMError("The AI answer was not valid JSON.", "bad_output")
    if not isinstance(data, dict):
        raise LLMError("The AI answer had the wrong shape (expected a JSON object).", "bad_output")
    return data


def _log_call(purpose, items, provider, model, ok, error):
    """Record every call in llm_calls (proves 'rerun = 0 AI calls').

    Logging must never break the AI feature, so any problem here is ignored
    (for example when there is no Flask app context or the table is missing).
    """
    try:
        from db import get_db

        db = get_db()
        db.execute(
            "INSERT INTO llm_calls (purpose, items, provider, model, ok, error, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (purpose, items, provider, model, 1 if ok else 0, error,
             datetime.now(timezone.utc).isoformat(timespec="seconds")),
        )
        db.commit()
    except Exception:
        pass

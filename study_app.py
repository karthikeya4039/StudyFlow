import io
import json
import logging
import os
import re
<<<<<<< HEAD
import secrets
import sqlite3
import time
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, Optional, Dict, cast, Sequence
from urllib.parse import quote
=======
import sqlite3
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, Dict, cast, Sequence
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073

import ollama
import requests
from docx import Document as DocxDocument
from dotenv import load_dotenv
from flask import Flask, flash, make_response, redirect, render_template, request, send_file, session, url_for
from PIL import Image
from pypdf import PdfReader
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate
from werkzeug.datastructures import FileStorage
from werkzeug.security import check_password_hash, generate_password_hash
<<<<<<< HEAD
from werkzeug.utils import secure_filename
=======
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
from xml.sax.saxutils import escape

from database import get_db_connection, initialize_database

<<<<<<< HEAD
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=False)
DB_PATH = BASE_DIR / "database" / "study.db"
OLLAMA_URL = (os.getenv("OLLAMA_URL") or "http://127.0.0.1:11434").strip().rstrip("/")
LLM_MODEL = (os.getenv("LLM_MODEL") or "").strip()
OLLAMA_MODEL = (os.getenv("OLLAMA_MODEL") or "llama3.2").strip()
OLLAMA_API_KEY = (os.getenv("OLLAMA_API_KEY") or "").strip()
if OLLAMA_API_KEY.lower() in {"", "your_ollama_api_key_here", "change-me", "changeme"}:
    OLLAMA_API_KEY = ""
LLM_PROVIDER = (os.getenv("LLM_PROVIDER") or "gemini").strip().lower()
SUPPORTED_LLM_PROVIDERS = {"ollama", "gemini", "openai_compatible"}
if LLM_PROVIDER not in SUPPORTED_LLM_PROVIDERS:
    raise ValueError(f"Unsupported LLM_PROVIDER {LLM_PROVIDER!r}; choose ollama, gemini, or openai_compatible.")
LLM_FALLBACK_PROVIDER = (os.getenv("LLM_FALLBACK_PROVIDER") or "").strip().lower()
if LLM_FALLBACK_PROVIDER and LLM_FALLBACK_PROVIDER not in SUPPORTED_LLM_PROVIDERS:
    raise ValueError("LLM_FALLBACK_PROVIDER must be ollama, gemini, openai_compatible, or empty.")
if LLM_FALLBACK_PROVIDER == LLM_PROVIDER:
    LLM_FALLBACK_PROVIDER = ""
GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or "").strip()
GEMINI_MODEL = (os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite").strip()
OPENAI_API_KEY = (
    os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_COMPATIBLE_API_KEY") or ""
).strip()
OPENAI_BASE_URL = (
    os.getenv("OPENAI_BASE_URL")
    or os.getenv("OPENAI_COMPATIBLE_BASE_URL")
    or "https://api.groq.com/openai/v1"
).strip().rstrip("/")
OPENAI_COMPATIBLE_MODEL = (
    os.getenv("OPENAI_COMPATIBLE_MODEL") or "llama-3.3-70b-versatile"
).strip()
if not LLM_MODEL and LLM_PROVIDER == "gemini":
    LLM_MODEL = GEMINI_MODEL
elif not LLM_MODEL and LLM_PROVIDER == "openai_compatible":
    LLM_MODEL = OPENAI_COMPATIBLE_MODEL
elif not LLM_MODEL and LLM_PROVIDER == "ollama":
    LLM_MODEL = OLLAMA_MODEL

configured_secret = os.getenv("SECRET_KEY")
weak_secrets = {"", "change-me", "changeme", "secret", "your-secret-key", "default"}
is_production = os.getenv("FLASK_ENV", "").lower() == "production" or os.getenv("ENV", "").lower() == "production"
if not configured_secret or configured_secret.strip().lower() in weak_secrets:
    if is_production:
        raise RuntimeError("A strong SECRET_KEY environment variable is required in production.")
    configured_secret = os.urandom(32).hex()
    logger = logging.getLogger("study_assistant")
    logger.warning("SECRET_KEY is missing or weak; using a process-local random key. Set SECRET_KEY for persistent sessions.")

try:
    AI_MAX_RETRIES = max(1, min(int(os.getenv("AI_MAX_RETRIES", "3")), 10))
except (TypeError, ValueError):
    AI_MAX_RETRIES = 3
=======
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "study.db"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
SECRET_KEY = os.getenv("SECRET_KEY") or os.urandom(24).hex()
AI_MAX_RETRIES = int(os.getenv("AI_MAX_RETRIES", "3"))
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("study_assistant")

app = Flask(__name__)
<<<<<<< HEAD
app.config["SECRET_KEY"] = configured_secret
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = is_production
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
=======
app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073

initialize_database()


<<<<<<< HEAD
def generate_csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return cast(str, token)


@app.context_processor
def inject_csrf_token():
    return {"csrf_token": generate_csrf_token()}


@app.before_request
def enforce_csrf():
    if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
        return None
    if app.testing:
        return None
    submitted = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
    if not submitted or not secrets.compare_digest(submitted, generate_csrf_token()):
        return render_template("quiz_error.html", message="Invalid or missing CSRF token."), 403
    return None


=======
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def parse_quiz_answer(answer: Any, options: list[str]) -> str:
    normalized_answer = normalize_text(answer)
    if not normalized_answer:
        return ""

    if normalized_answer.isdigit():
        index = int(normalized_answer) - 1
        if 0 <= index < len(options):
            return options[index]

    if normalized_answer.upper() in {"A", "B", "C", "D"}:
        index = ord(normalized_answer.upper()) - ord("A")
        if 0 <= index < len(options):
            return options[index]

    for option in options:
        if normalize_text(option).lower() == normalized_answer.lower():
            return option

    return normalized_answer


def store_generated_quiz(username: str, topic: str, quiz: list[dict[str, Any]]) -> int:
    payload = json.dumps(quiz)
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO generated_quizzes (username, topic, payload) VALUES (?, ?, ?)",
            (username, topic, payload),
        )
        conn.commit()
        last_id = cursor.lastrowid
        if last_id is None:
            raise RuntimeError("Failed to store generated quiz and obtain its ID.")
        return cast(int, last_id)


def load_generated_quiz(quiz_id: int, username: str) -> list[dict[str, Any]]:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT payload FROM generated_quizzes WHERE id = ? AND username = ?",
            (quiz_id, username),
        )
        row = cursor.fetchone()
    if row is None:
        return []
    try:
        return cast(list[dict[str, Any]], json.loads(row["payload"]))
    except Exception:
        return []


def delete_generated_quiz(quiz_id: int, username: str) -> None:
    with get_db_connection() as conn:
        conn.execute(
            "DELETE FROM generated_quizzes WHERE id = ? AND username = ?",
            (quiz_id, username),
        )
        conn.commit()


def cleanup_stale_generated_quizzes(max_age_seconds: int = 86400) -> int:
    """Delete generated quizzes older than max_age_seconds and return the number removed."""
    interval = f"-{max_age_seconds} seconds"
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM generated_quizzes WHERE created_at < datetime('now', ?)",
            (interval,),
        )
        deleted = cursor.rowcount
        conn.commit()
    return deleted


def clean_and_fix_json(json_str: str) -> str:
    """
    Best-effort clean of a noisy JSON-like string coming from the AI.
    - Escape unescaped quotes inside string values
    - Attempt to extract the first JSON array or object found
    - Normalize a couple of common formatting mistakes (missing commas between objects, stray code fences)
    Returns a string that can be retried by json.loads.
    """
    if not json_str:
        return ""

    # strip common markdown/code fences
    candidate = re.sub(r'```(?:json)?', '', json_str).strip()

    # try to extract a JSON array first
    m = re.search(r'(\[\s*[\s\S]*\])', candidate)
    if m:
        candidate = m.group(1)

    # basic fixes: ensure objects are comma-separated, escape stray unescaped quotes inside values
    def escape_unquoted_quotes(s: str) -> str:
        parts = s.splitlines()
        out = []
        for line in parts:
            # naive: when a line looks like "key": "some text" we escape internal raw quotes
            if re.match(r"^\s*\".+\"\s*:\s*\".*\"\s*,?\s*$", line):
                key, rest = line.split(':', 1)
                val = rest.strip().rstrip(',')
                # remove surrounding quotes then re-escape
                inner = val[1:-1] if val.startswith('"') and val.endswith('"') else val
                inner_escaped = inner.replace('"', '\\"')
                comma = ',' if line.strip().endswith(',') else ''
                out.append(f"{key}: \"{inner_escaped}\"{comma}")
            else:
                out.append(line)
        return "\n".join(out)

    candidate = escape_unquoted_quotes(candidate)
    candidate = re.sub(r'\}\s*\{', '},\n{', candidate)
    # if options or answers get stuck next to closing brackets, add separator
    candidate = re.sub(r'\]\s*\"(answer|question|options)\"', r'],\n"\1"', candidate)

    return candidate


<<<<<<< HEAD
def is_cloud_provider() -> bool:
    return "ollama.com" in OLLAMA_URL.lower() or bool(OLLAMA_API_KEY)


def get_ollama_client() -> ollama.Client:
    kwargs: dict[str, Any] = {"host": OLLAMA_URL}
    if OLLAMA_API_KEY:
        kwargs["headers"] = {"Authorization": f"Bearer {OLLAMA_API_KEY}"}
    return ollama.Client(**kwargs)


class ProviderError(RuntimeError):
    def __init__(self, provider: str, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.provider = provider
        self.status_code = status_code


def map_provider_error(
    status_code: Optional[int],
    error_text: str = "",
    provider: str = "ollama",
) -> str:
    text = (error_text or "").lower()
    provider_name = {
        "ollama": "Ollama",
        "gemini": "Gemini",
        "openai_compatible": "OpenAI-compatible provider",
    }.get(provider, "AI provider")
    if status_code == 401 or "401" in text or "unauthorized" in text or "invalid api key" in text:
        key_name = {
            "ollama": "OLLAMA_API_KEY",
            "gemini": "GEMINI_API_KEY",
            "openai_compatible": "OPENAI_API_KEY",
        }.get(provider, "provider API key")
        return f"{provider_name} authentication failed (401): check {key_name}."
    if status_code == 402 or "402" in text or "credits" in text or "billing" in text:
        if provider == "ollama":
            return (
                "Ollama Cloud billing or credits issue (402). To use another provider, set "
                "LLM_PROVIDER=gemini or LLM_PROVIDER=openai_compatible and add its API key in .env."
            )
        return f"{provider_name} billing or credits issue (402): add credits or configure a fallback provider."
    if status_code == 429 or "429" in text or "rate limit" in text:
        return f"{provider_name} rate limit (429): wait briefly, then retry."
    if "timeout" in text or "timed out" in text:
        return f"{provider_name} timed out. Check network connectivity and try again."
    if "connection" in text or "network" in text or "name resolution" in text:
        return f"Could not reach {provider_name}. Check its URL and network connectivity."
    return f"{provider_name} error: {error_text or 'unknown error'}"


def ollama_health_status() -> tuple[bool, str]:
    if LLM_PROVIDER != "ollama":
        provider_key = GEMINI_API_KEY if LLM_PROVIDER == "gemini" else OPENAI_API_KEY
        key_name = "GEMINI_API_KEY" if LLM_PROVIDER == "gemini" else "OPENAI_API_KEY"
        if not provider_key or provider_key.lower() in {
            "your_gemini_api_key_here",
            "your_openai_compatible_api_key_here",
            "your_openai_api_key_here",
            "change-me",
            "changeme",
        }:
            return False, f"Missing {key_name} for the configured {LLM_PROVIDER} provider."
        return True, f"{LLM_PROVIDER} is configured; local Ollama health check skipped."

    if is_cloud_provider() and not OLLAMA_API_KEY:
        return False, "Missing OLLAMA_API_KEY for Ollama Cloud. Add it to .env or process environment."

    headers = {"Authorization": f"Bearer {OLLAMA_API_KEY}"} if OLLAMA_API_KEY else {}
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", headers=headers, timeout=5)
        if response.status_code == 200:
            return True, "AI provider is available."

        try:
            detail = response.json().get("error", "")
        except Exception:
            detail = response.text[:300]
        message = map_provider_error(response.status_code, str(detail))
        logger.warning("AI provider health check failed: %s", message)
        return False, message
    except requests.Timeout:
        message = "AI provider timed out. Check network connectivity and try again."
        logger.warning(message)
        return False, message
    except requests.RequestException as exc:
        message = map_provider_error(None, str(exc))
        logger.warning("AI provider health check failed: %s", exc)
        return False, message


def ollama_health_check() -> bool:
    return ollama_health_status()[0]


def extract_openai_content(payload: dict[str, Any]) -> str:
    choices = payload.get("choices")
    if isinstance(choices, list) and choices:
        message = choices[0].get("message", {}) if isinstance(choices[0], dict) else {}
        content = message.get("content") if isinstance(message, dict) else None
        if isinstance(content, str):
            return content.strip()
        if isinstance(content, list):
            return "".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict) and isinstance(item.get("text", ""), str)
            ).strip()
    raise RuntimeError("AI provider returned an unsupported OpenAI-compatible response.")


def _raise_http_provider_error(provider: str, response: requests.Response) -> None:
    try:
        payload = response.json()
        detail = payload.get("error", payload)
        if isinstance(detail, dict):
            detail = detail.get("message", detail)
        detail_text = str(detail)
    except (ValueError, AttributeError):
        detail_text = response.text[:500]
    raise ProviderError(
        provider,
        map_provider_error(response.status_code, detail_text, provider),
        response.status_code,
    )


def _check_response(response: requests.Response, provider: str) -> dict[str, Any]:
    if not response.ok:
        _raise_http_provider_error(provider, response)
    try:
        payload = response.json()
    except ValueError as exc:
        raise RuntimeError(f"{provider} returned invalid JSON.") from exc
    if not isinstance(payload, dict):
        raise RuntimeError(f"{provider} returned an unsupported response.")
    return payload


def _call_gemini(prompt: str, system_prompt: Optional[str]) -> str:
    if not GEMINI_API_KEY or GEMINI_API_KEY.lower() in {"your_gemini_api_key_here", "change-me", "changeme"}:
        raise ProviderError("gemini", "Missing GEMINI_API_KEY. Add a Gemini API key to .env.")
    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{quote(LLM_MODEL if LLM_PROVIDER == 'gemini' and LLM_MODEL else GEMINI_MODEL, safe='')}:generateContent"
    )
    contents: list[dict[str, Any]] = [{"role": "user", "parts": [{"text": prompt}]}]
    body: dict[str, Any] = {"contents": contents, "generationConfig": {"maxOutputTokens": 2048}}
    if system_prompt:
        body["systemInstruction"] = {"parts": [{"text": system_prompt}]}
    response = requests.post(
        endpoint,
        headers={"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"},
        json=body,
        timeout=60,
    )
    payload = _check_response(response, "gemini")
    candidates = payload.get("candidates")
    if isinstance(candidates, list) and candidates:
        content = candidates[0].get("content", {})
        parts = content.get("parts", []) if isinstance(content, dict) else []
        text = "".join(
            part.get("text", "")
            for part in parts
            if isinstance(part, dict) and isinstance(part.get("text", ""), str)
        ).strip()
        if text:
            return text
    raise RuntimeError("Gemini returned no text content.")


def _call_openai_compatible(prompt: str, system_prompt: Optional[str]) -> str:
    if not OPENAI_API_KEY or OPENAI_API_KEY.lower() in {
        "your_openai_compatible_api_key_here",
        "your_openai_api_key_here",
        "change-me",
        "changeme",
    }:
        raise ProviderError(
            "openai_compatible",
            "Missing OPENAI_API_KEY. Add a Groq or OpenRouter API key to .env.",
        )
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    response = requests.post(
        f"{OPENAI_BASE_URL}/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": LLM_MODEL if LLM_PROVIDER == "openai_compatible" and LLM_MODEL else OPENAI_COMPATIBLE_MODEL,
            "messages": messages,
            "max_tokens": 2048,
        },
        timeout=60,
    )
    return extract_openai_content(_check_response(response, "openai_compatible"))


def _call_provider(provider: str, prompt: str, system_prompt: Optional[str], retries: int) -> str:
    try:
        if provider == "gemini":
            return _call_gemini(prompt, system_prompt)
        if provider == "openai_compatible":
            return _call_openai_compatible(prompt, system_prompt)
        if provider != "ollama":
            raise ValueError(f"Unsupported LLM provider: {provider}")

        for attempt in range(1, retries + 1):
            try:
                messages = [{"role": "user", "content": prompt}]
                if system_prompt:
                    messages.insert(0, {"role": "system", "content": system_prompt})

                ollama_model = LLM_MODEL if LLM_PROVIDER == "ollama" and LLM_MODEL else OLLAMA_MODEL
                response = get_ollama_client().chat(model=ollama_model, messages=messages, options={"num_predict": 2048})
                content = None
                try:
                    content = getattr(response, "message", None)
                    if content is not None and hasattr(content, "content"):
                        content = content.content
                except Exception:
                    content = None

                if not content and isinstance(response, dict):
                    resp_dict = cast(Dict[str, Any], response)
                    if "message" in resp_dict and isinstance(resp_dict["message"], dict):
                        content = cast(Dict[str, Any], resp_dict["message"]).get("content")
                    elif "choices" in resp_dict and isinstance(resp_dict["choices"], list) and resp_dict["choices"]:
                        first = resp_dict["choices"][0]
                        if isinstance(first, dict):
                            first_dict = cast(Dict[str, Any], first)
                            msg = first_dict.get("message")
                            if isinstance(msg, dict):
                                content = cast(Dict[str, Any], msg).get("content")
                            else:
                                content = first_dict.get("content")

                if not content and isinstance(response, (list, tuple)) and response:
                    resp_seq = cast(Sequence[Any], response)
                    first = resp_seq[0]
                    if hasattr(first, "message") and hasattr(first.message, "content"):
                        content = first.message.content
                    elif isinstance(first, dict):
                        first_dict = cast(Dict[str, Any], first)
                        msg = first_dict.get("message")
                        if isinstance(msg, dict):
                            content = cast(Dict[str, Any], msg).get("content") or first_dict.get("content")
                        else:
                            content = first_dict.get("content")

                if not content:
                    content = str(response) if response else ""
                content = (content or "").strip()
                if content:
                    return content
                raise RuntimeError("AI returned an empty response")
            except Exception as exc:
                logger.warning("%s request failed on attempt %s/%s: %s", provider, attempt, retries, exc)
                status_code = getattr(exc, "status_code", None)
                if status_code is None:
                    response = getattr(exc, "response", None)
                    status_code = getattr(response, "status_code", None)
                if status_code in {401, 402, 429} or isinstance(exc, (requests.Timeout, TimeoutError)):
                    raise ProviderError(
                        provider,
                        map_provider_error(status_code, str(exc), provider),
                        status_code,
                    ) from exc
                if attempt == retries:
                    raise ProviderError(
                        provider,
                        map_provider_error(status_code, str(exc), provider),
                        status_code,
                    ) from exc
                time.sleep(2)
    except requests.RequestException as exc:
        raise ProviderError(provider, map_provider_error(None, str(exc), provider)) from exc

    raise RuntimeError("Unable to reach the AI service after multiple attempts")


def call_ollama(prompt: str, system_prompt: Optional[str] = None, retries: int = AI_MAX_RETRIES) -> str:
    try:
        return _call_provider(LLM_PROVIDER, prompt, system_prompt, retries)
    except ProviderError as exc:
        if LLM_FALLBACK_PROVIDER and exc.status_code in {402, 429}:
            logger.warning(
                "%s failed with HTTP %s; trying configured fallback provider %s",
                exc.provider,
                exc.status_code,
                LLM_FALLBACK_PROVIDER,
            )
            try:
                return _call_provider(LLM_FALLBACK_PROVIDER, prompt, system_prompt, retries)
            except Exception as fallback_exc:
                raise RuntimeError(f"{exc} Fallback provider also failed: {fallback_exc}") from fallback_exc
        raise
=======
def ollama_health_check() -> bool:
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        return response.status_code == 200
    except requests.RequestException as exc:
        logger.warning("Ollama health check failed: %s", exc)
        return False


def call_ollama(prompt: str, system_prompt: Optional[str] = None, retries: int = AI_MAX_RETRIES) -> str:
    if not ollama_health_check():
        raise RuntimeError("Ollama service is unavailable")

    for attempt in range(1, retries + 1):
        try:
            messages = [{"role": "user", "content": prompt}]
            if system_prompt:
                messages.insert(0, {"role": "system", "content": system_prompt})

            response = ollama.chat(model=OLLAMA_MODEL, messages=messages, options={"num_predict": 2048})
            # Response shape can vary depending on ollama client version: try several fallbacks
            content = None
            try:
                # preferred object shape
                content = getattr(response, "message", None)
                if content is not None and hasattr(content, "content"):
                    content = content.content
            except Exception:
                content = None

            if not content and isinstance(response, dict):
                # try common dict shapes
                resp_dict = cast(Dict[str, Any], response)
                if "message" in resp_dict and isinstance(resp_dict["message"], dict):
                    content = cast(Dict[str, Any], resp_dict["message"]).get("content")
                elif "choices" in resp_dict and isinstance(resp_dict["choices"], list) and resp_dict["choices"]:
                    # e.g. {choices: [{message: {content: ...}}]}
                    first = resp_dict["choices"][0]
                    if isinstance(first, dict):
                        # Safely handle possible shapes where "message" may be a dict or missing
                        first_dict = cast(Dict[str, Any], first)
                        msg = first_dict.get("message")
                        if isinstance(msg, dict):
                            content = cast(Dict[str, Any], msg).get("content")
                        else:
                            content = first_dict.get("content")
                    else:
                        content = None

            if not content and isinstance(response, (list, tuple)) and response:
                # try first element (cast to Sequence for typing)
                resp_seq = cast(Sequence[Any], response)
                first = resp_seq[0]
                # if it's an object-like with .message.content
                if hasattr(first, "message") and hasattr(first.message, "content"):
                    content = first.message.content
                elif isinstance(first, dict):
                    first_dict = cast(Dict[str, Any], first)
                    # prefer nested message content when present
                    msg = first_dict.get("message")
                    if isinstance(msg, dict):
                        content = cast(Dict[str, Any], msg).get("content") or first_dict.get("content")
                    else:
                        content = first_dict.get("content")

            # last resort: stringify response
            if not content:
                try:
                    content = str(response)
                except Exception:
                    content = ""

            content = (content or "").strip()
            if content:
                return content
            raise RuntimeError("AI returned an empty response")
        except Exception as exc:
            logger.warning("Ollama request failed on attempt %s/%s: %s", attempt, retries, exc)
            if attempt < retries:
                time.sleep(2)

    raise RuntimeError("Unable to reach the AI service after multiple attempts")
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073


def extract_text_from_file(file_storage: FileStorage) -> tuple[str, Optional[str]]:
    if file_storage is None:
        return "", "No file was provided."

    filename = (file_storage.filename or "").lower()
    allowed_extensions = {
        ".pdf": "PDF",
        ".docx": "DOCX",
        ".txt": "TXT",
        ".png": "PNG",
        ".jpg": "JPG",
        ".jpeg": "JPEG",
        ".gif": "GIF",
    }
    extension = Path(filename).suffix.lower()
    if extension not in allowed_extensions:
        return "", f"Unsupported file type: {extension or 'none'}. Please upload a PDF, DOCX, TXT, or image file (PNG/JPG/GIF)."

    max_bytes = 5 * 1024 * 1024
    file_storage.stream.seek(0, os.SEEK_END)
    file_size = file_storage.stream.tell()
    file_storage.stream.seek(0)
    if file_size > max_bytes:
        return "", "The uploaded file is too large. Please keep it under 5MB."

    try:
        if extension == ".pdf":
            reader = PdfReader(file_storage.stream)
            if not reader.pages:
                return "", "No extractable text was found in the PDF."
            text_parts = []
            for page in reader.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
            text = "\n".join(part for part in text_parts if part).strip()
            if not text:
                return "", "No extractable text was found in the PDF."

        elif extension == ".docx":
            document = DocxDocument(file_storage.stream)
            text = "\n".join(paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip())
            if not text:
                return "", "No extractable text was found in the DOCX file."

        elif extension in {".png", ".jpg", ".jpeg", ".gif"}:
            image = Image.open(file_storage.stream)
            width, height = image.size
            format_name = image.format or allowed_extensions[extension]
            mode = image.mode
            text_parts = [
                f"Image file detected: {format_name}, {width}x{height}, mode {mode}."
            ]
            extracted_text = ""
            try:
                import pytesseract
                file_storage.stream.seek(0)
                image = Image.open(file_storage.stream)
                extracted_text = pytesseract.image_to_string(image).strip()
<<<<<<< HEAD
            except Exception as exc:
                logger.warning("OCR extraction unavailable: %s", exc)
=======
            except ImportError:
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
                extracted_text = ""
            except Exception:
                extracted_text = ""

            if extracted_text:
                text_parts.append("Extracted text from the image:")
                text_parts.append(extracted_text)
            else:
                text_parts.append(
                    "No text could be extracted from the image. "
                    "Answer based on the available metadata and any visible text."
                )
            text = "\n\n".join(text_parts).strip()

        else:
            raw_bytes = file_storage.read()
            try:
                text = raw_bytes.decode("utf-8")
            except UnicodeDecodeError:
                text = raw_bytes.decode("latin-1")
            if not text.strip():
                return "", "The text file is empty."

        max_chars = 12000
        if len(text) > max_chars:
            text = text[:max_chars] + "\n\n[Truncated: content exceeded the maximum length for analysis.]"
        return text, None
    except Exception as exc:
        logger.exception("Failed to extract text from %s: %s", filename, exc)
        return "", "The file could not be read. Please try another file."


def strip_label(text: str) -> str:
    return re.sub(r"^[A-Da-d1-4][.)]\s*", "", text).strip()


def extract_quiz_payload(raw_content: str) -> Optional[list[dict[str, Any]]]:
    """
    Extract a list of question dicts from raw AI output.
    Strategy:
    1. Remove code fences and try to json.loads the first full JSON array seen.
    2. Try to locate a JSON object that contains a "questions" list.
    3. Fallback: scan for individual JSON objects and decode each; return the list of successfully parsed objects (best-effort repair).
    """
    if not raw_content:
        return None

    cleaned_content = re.sub(r"```(?:json)?", "", raw_content).strip()
    if cleaned_content.endswith("```"):
        cleaned_content = cleaned_content[:-3].strip()

    # Primary attempts: array or single object with questions
    for candidate in [cleaned_content, clean_and_fix_json(cleaned_content)]:
        try:
            match = re.search(r"\[[\s\S]*\]", candidate)
            if match:
                parsed = json.loads(match.group())
                if isinstance(parsed, list):
                    return parsed

            match_object = re.search(r"\{[\s\S]*\}", candidate)
            if match_object:
                parsed_object = json.loads(match_object.group())
                if isinstance(parsed_object, dict) and isinstance(parsed_object.get("questions"), list):
                    return parsed_object["questions"]
        except json.JSONDecodeError as exc:
            logger.warning("Quiz payload parsing failed: %s", exc)

    # Fallback heuristic: attempt to find and parse individual JSON objects inside the text.
    # This helps recover when the model truncated the array or returned extra text.
    objects = re.findall(r"\{[\s\S]*?\}", cleaned_content)
    recovered = []
    for o in objects:
        try:
            j = json.loads(o)
            if isinstance(j, dict) and all(k in j for k in ("question", "options", "answer")):
                recovered.append(j)
        except Exception:
            # ignore objects that aren't valid JSON
            continue

    if recovered:
        return recovered

    return None


def login_required(view_func):
<<<<<<< HEAD
    @wraps(view_func)
=======
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
    def wrapped(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
<<<<<<< HEAD
=======

    wrapped.__name__ = view_func.__name__
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
    return wrapped


@app.before_request
def log_request():
    logger.info("%s %s", request.method, request.path)


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    logger.info("%s %s -> %s", request.method, request.path, response.status_code)
    return response


@app.errorhandler(404)
def page_not_found(_):
    return render_template("quiz_error.html", message="The requested page could not be found."), 404


@app.errorhandler(500)
def server_error(_):
    return render_template("quiz_error.html", message="A server error occurred. Please try again later."), 500


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = normalize_text(request.form.get("username", ""))
        password = request.form.get("password", "")

        if not username or not password:
            flash("Username and password are required.", "error")
            return render_template("register.html")

        if len(username) < 3 or len(password) < 6:
            flash("Username must be at least 3 characters and password at least 6 characters.", "error")
            return render_template("register.html")

        hashed_password = generate_password_hash(password)
        try:
            with get_db_connection() as conn:
                conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
                conn.commit()
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already taken. Please choose another.", "error")
        except Exception as exc:
            logger.exception("Registration failed: %s", exc)
            flash("Registration failed. Please try again.", "error")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = normalize_text(request.form.get("username", ""))
        password = request.form.get("password", "")

        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()

        if user and check_password_hash(user[2], password):
            session.clear()
            session["username"] = username
            return redirect(url_for("home"))

        flash("Invalid username or password. Please try again.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return render_template("logout.html")


@app.route("/")
def home():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", username=session["username"])


@app.route("/chat", methods=["GET", "POST"])
@login_required
def chat():
    answer = ""

    if request.method == "POST":
        question = normalize_text(request.form.get("question", ""))
        attachment = request.files.get("attachment")
        attachment_name = None
        extracted_text = ""
        error_message = None

        if attachment and attachment.filename:
            attachment_name = attachment.filename
            extracted_text, error_message = extract_text_from_file(attachment)
            if error_message:
                answer = error_message
            else:
                if question:
                    prompt = (
                        "Here is the content of an uploaded document:\n\n"
                        f"{extracted_text}\n\n"
                        f"User question: {question}"
                    )
                else:
                    prompt = extracted_text

        if not answer and (question or extracted_text):
            try:
                if attachment_name and not question:
                    system_prompt = (
                        "You are an expert assistant that can read documents and describe images. "
                        "If the attached file contains text, summarize the content clearly and concisely. "
                        "If it is an image, describe the visible content, any detected text, and the overall meaning. "
                        "Keep the answer helpful and easy to understand."
                    )
                else:
                    system_prompt = (
                        "You are an expert AI tutor and programming instructor. "
                        "Always answer educational questions clearly and accurately. "
                        "Use simple English and provide examples where helpful."
                    )
                answer = call_ollama(prompt if attachment_name else question, system_prompt=system_prompt)
                with get_db_connection() as conn:
                    history_question = question or f"[Uploaded file: {attachment_name}]"
                    conn.execute(
<<<<<<< HEAD
                        "INSERT INTO chat_history (username, question, answer, attachment_name) VALUES (?, ?, ?, ?)",
                        (session["username"], history_question, answer, attachment_name),
=======
                        "INSERT INTO chat_history (username, question, answer) VALUES (?, ?, ?)",
                        (session["username"], history_question, answer),
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
                    )
                    conn.commit()
            except Exception as exc:
                logger.exception("Chat generation failed: %s", exc)
                answer = (
                    "⚠️ The AI service is currently unavailable. "
                    "Please try again in a moment."
                )
        elif not answer:
            answer = "Please enter a question or attach a file."

    response = make_response(render_template("chat.html", answer=answer))
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@app.route("/notes", methods=["GET", "POST"])
@login_required
def notes():
    if request.method == "POST":
        title = normalize_text(request.form.get("title", ""))
        content = request.form.get("content", "").strip()

        if not title or not content:
            flash("Title and content are required.", "error")
        else:
            with get_db_connection() as conn:
                conn.execute(
                    "INSERT INTO notes (title, content, username) VALUES (?, ?, ?)",
                    (title, content, session["username"]),
                )
                conn.commit()
            flash("Note saved successfully.", "success")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM notes WHERE username = ? ORDER BY id DESC", (session["username"],))
        all_notes = cursor.fetchall()

    return render_template("notes.html", notes=all_notes)


@app.route("/download_note/<int:note_id>")
@login_required
def download_note(note_id: int):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT title, content FROM notes WHERE id = ? AND username = ?",
            (note_id, session["username"]),
        )
        note = cursor.fetchone()

    if note is None:
        flash("Note not found.", "error")
        return redirect(url_for("notes"))

    buffer = io.BytesIO()
    pdf = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
<<<<<<< HEAD
    story = [Paragraph(escape(note[0]), styles["Title"]), Preformatted(escape(note[1]), styles["Code"])]
    pdf.build(story)
    buffer.seek(0)

    download_name = secure_filename(f"{note[0]}.pdf") or "note.pdf"
    return send_file(buffer, as_attachment=True, download_name=download_name, mimetype="application/pdf")


@app.route("/delete/<int:note_id>", methods=["POST"])
=======
    story = [Paragraph(escape(note[0]), styles["Title"]), Preformatted(note[1], styles["Code"])]
    pdf.build(story)
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name=f"{note[0]}.pdf", mimetype="application/pdf")


@app.route("/delete/<int:note_id>")
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
@login_required
def delete_note(note_id: int):
    with get_db_connection() as conn:
        conn.execute("DELETE FROM notes WHERE id = ? AND username = ?", (note_id, session["username"]))
        conn.commit()
    return redirect(url_for("notes"))


@app.route("/edit/<int:note_id>", methods=["GET", "POST"])
@login_required
def edit_note(note_id: int):
    if request.method == "POST":
        title = normalize_text(request.form.get("title", ""))
        content = request.form.get("content", "").strip()

        if not title or not content:
            flash("Title and content are required.", "error")
        else:
            with get_db_connection() as conn:
                conn.execute(
                    "UPDATE notes SET title = ?, content = ? WHERE id = ? AND username = ?",
                    (title, content, note_id, session["username"]),
                )
                conn.commit()
            return redirect(url_for("notes"))

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM notes WHERE id = ? AND username = ?", (note_id, session["username"]))
        note = cursor.fetchone()

    if note is None:
        flash("Note not found.", "error")
        return redirect(url_for("notes"))

    return render_template("edit.html", note=note)


@app.route("/quiz")
@login_required
def quiz():
    return render_template("quiz.html")


@app.route("/generate_quiz", methods=["POST"])
@login_required
def generate_quiz():
    topic = normalize_text(request.form.get("topic", "Python")) or "Python"
    difficulty = normalize_text(request.form.get("difficulty", "Easy")) or "Easy"

    try:
        count = int(request.form.get("count", "5"))
        count = max(1, min(count, 20))
    except (TypeError, ValueError):
        count = 5

<<<<<<< HEAD
=======
    if not ollama_health_check():
        return render_template(
            "quiz_error.html",
            message="AI service is offline. Please ensure Ollama is running and the model is installed, then try again.",
        )

>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
    prompt = f"""Generate EXACTLY {count} multiple-choice questions.

Topic: {topic}
Difficulty: {difficulty}

Return ONLY valid JSON — no markdown, no code fences, no explanations.

Format:
[
  {{
    "question": "Question text here",
    "options": [
      "First option",
      "Second option",
      "Third option",
      "Fourth option"
    ],
    "answer": "Correct option text (must exactly match one of the options)"
  }}
]

Rules:
- Exactly {count} questions.
- Exactly 4 options per question.
- The answer field must exactly match one of the 4 options.
- No labels like A. B. C. D. or a) b) c) d) — just the plain option text.
- No markdown. No code fences. No comments. No extra text outside the JSON."""

    system_prompt = "You are a helpful quiz generation assistant. Return only valid JSON in the requested format."

    try:
        raw_content = call_ollama(prompt, system_prompt=system_prompt)
    except Exception as exc:
        logger.exception("Quiz generation failed: %s", exc)
        # If the underlying exception indicates Ollama, surface that specifically
        msg = str(exc) or "AI service error"
        return render_template("quiz_error.html", message=f"AI service error: {msg}")

    # attempt to parse the AI output (with repair)
    quiz_payload = extract_quiz_payload(raw_content)
    if not quiz_payload:
        snippet = (raw_content or "").strip()[:800]
        return render_template(
            "quiz_error.html",
            message=(
                f"The AI returned output that could not be parsed as valid quiz JSON for '{topic}'.\n"
                f"Raw response (truncated): {snippet}"
            ),
        )

    collected = []
    for question in quiz_payload:
        if not isinstance(question, dict):
            continue
        if not all(key in question for key in ("question", "options", "answer")):
            continue
        if not isinstance(question["options"], list) or len(question["options"]) != 4:
            continue

        options = [strip_label(str(option).strip()) for option in question["options"]]
        answer = parse_quiz_answer(question.get("answer", ""), options)
        if not answer:
            continue

        collected.append(
            {
                "question": str(question["question"]).strip(),
                "options": options,
                "answer": answer,
                "topic": topic,
            }
        )
        if len(collected) >= count:
            break

    if not collected:
        return render_template(
            "quiz_error.html",
            message=f"Could not extract any valid questions for '{topic}'. Try a different topic or try again later.",
        )

    if len(collected) < count:
        # If the AI produced fewer valid questions than requested, allow the quiz
        # to proceed with what we have and notify the user rather than failing.
        flash(
            f"The AI produced only {len(collected)} valid questions out of the {count} requested for '{topic}'. Using the {len(collected)} valid questions.",
            "warning",
        )

    cleanup_stale_generated_quizzes()
    quiz_data = collected[:count]
    quiz_id = store_generated_quiz(session["username"], topic, quiz_data)
    session["quiz_id"] = quiz_id
    session["quiz_topic"] = topic
    session["quiz"] = quiz_data
    return redirect(url_for("generated_quiz"))


@app.route("/generated_quiz")
@login_required
def generated_quiz():
    """Render the generated quiz via GET so the browser can land on a safe GET URL.
    This lets client-side JS replace the POST URL after generation (avoids 405 on reload).
    """
    topic = session.get("quiz_topic", "AI Quiz")
    quiz_id = None
    try:
        quiz_id = int(session.get("quiz_id", 0))
    except (TypeError, ValueError):
        quiz_id = None

    quiz = []
    if quiz_id is not None:
        quiz = load_generated_quiz(quiz_id, session["username"])

    if not quiz:
        quiz = session.get("quiz", [])

    if not quiz:
        flash("No quiz found. Please generate a new quiz.", "error")
        return redirect(url_for("quiz"))

    return render_template("generated_quiz.html", quiz=quiz)


@app.route("/submit_quiz", methods=["POST"])
@login_required
def submit_quiz():
    topic = session.get("quiz_topic", "AI Quiz")
    quiz_id = None
    try:
        quiz_id = int(session.get("quiz_id", 0))
    except (TypeError, ValueError):
        quiz_id = None

    quiz = []
    if quiz_id is not None:
        quiz = load_generated_quiz(quiz_id, session["username"])

    if not quiz:
        quiz = session.get("quiz", [])
        if quiz and isinstance(quiz, list):
            flash(
                "Using fallback quiz data from session. Please generate a new quiz soon.",
                "warning",
            )

    if not quiz:
        flash("No quiz found. Please generate a new quiz.", "error")
        return redirect(url_for("quiz"))

    score = 0
    results = []

    for index, question in enumerate(quiz):
        user_answer = normalize_text(request.form.get(f"q{index + 1}", ""))
        correct_answer = normalize_text(question.get("answer", ""))
        is_correct = user_answer.lower() == correct_answer.lower()
        if is_correct:
            score += 1

        results.append(
            {
                "question": question["question"],
                "user_answer": user_answer if user_answer else "(Not answered)",
                "correct_answer": correct_answer,
                "is_correct": is_correct,
            }
        )

    with get_db_connection() as conn:
        conn.execute(
            "INSERT INTO quiz_history (username, topic, score, total) VALUES (?, ?, ?, ?)",
            (session["username"], topic, score, len(quiz)),
        )
        conn.commit()

    if quiz_id is not None:
        delete_generated_quiz(quiz_id, session["username"])

    session.pop("quiz_id", None)
    session.pop("quiz", None)
    session.pop("quiz_topic", None)

    return render_template("quiz_result.html", score=score, total=len(quiz), results=results)


@app.route("/dashboard")
@login_required
def dashboard():
    username = session["username"]

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM notes WHERE username = ?", (username,))
        notes_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM quiz_history WHERE username = ?", (username,))
        quiz_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM chat_history WHERE username = ?", (username,))
        ai_count = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(DISTINCT day) FROM (
                SELECT DATE(quiz_date) AS day FROM quiz_history WHERE username = ?
                UNION ALL
                SELECT DATE(chat_date) AS day FROM chat_history WHERE username = ?
            )
            """,
            (username, username),
        )
        streak = cursor.fetchone()[0]

    hour = datetime.now().hour
    if hour < 12:
        greeting = "Good Morning ☀️"
    elif hour < 18:
        greeting = "Good Afternoon 🌤️"
    else:
        greeting = "Good Evening 🌙"

    return render_template(
        "dashboard.html",
        total_notes=notes_count,
        total_quiz=quiz_count,
        ai_count=ai_count,
        streak=streak,
        greeting=greeting,
    )


@app.route("/chat_history")
@login_required
def chat_history():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT question, answer, chat_date FROM chat_history WHERE username = ? ORDER BY id DESC",
            (session["username"],),
        )
        chats = cursor.fetchall()

    return render_template("chat_history.html", chats=chats)


if __name__ == "__main__":
    app.run(debug=True)

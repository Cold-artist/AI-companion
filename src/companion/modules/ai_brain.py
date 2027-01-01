"""AI Brain — Phase 5+7: Ollama local inference with memory context injection.

Responsibilities (Module 3 per PRD §15.2):
- Maintain multi-turn in-session conversation context.
- Inject persistent memory context from MemoryEngine into every prompt.
- Send requests to the local Ollama REST API (http://127.0.0.1:11434).
- Detect Ollama availability; degrade gracefully when it is not running.
- Route requests to the correct handler (currently: local LLM only).
- Run inference in a background thread so the Qt UI stays responsive.
- Save every exchange to MemoryEngine for cross-session persistence.
"""

from __future__ import annotations

import json
import logging
import threading
import urllib.error
import urllib.request
from typing import Callable

logger = logging.getLogger("companion.ai_brain")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

OLLAMA_BASE = "http://127.0.0.1:11434"
OLLAMA_CHAT_URL = f"{OLLAMA_BASE}/api/chat"
OLLAMA_TAGS_URL = f"{OLLAMA_BASE}/api/tags"
OLLAMA_PULL_URL = f"{OLLAMA_BASE}/api/pull"

# Preferred models in priority order (first available wins).
# Primary: qwen2.5:3b — 1.9 GB on disk, ~2 GB VRAM, confirmed working on
# RTX 3050 6 GB. Fast, reliable, no context-limit issues for everyday tasks.
# Fallbacks cover cases where the user has a different model pulled.
PREFERRED_MODELS = [
    "qwen2.5:3b",
    "qwen2.5:3b-instruct",
    "qwen3:4b",
    "llama3.2:3b",
    "gemma3:4b",
    "qwen2:1.5b",   # ultra-light last-resort fallback
]

# Keep at most this many user+assistant turn pairs in context (each pair = 2 messages).
MAX_CONTEXT_TURNS = 10

CONNECT_TIMEOUT = 3   # seconds — detecting Ollama availability
INFERENCE_TIMEOUT = 120  # seconds — waiting for a full response


# ---------------------------------------------------------------------------
# Low-level Ollama helpers (pure functions, no Qt dependency)
# ---------------------------------------------------------------------------

def _http_get_json(url: str, timeout: float) -> dict | None:
    """GET a JSON endpoint; return None on any error."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        logger.debug("HTTP GET %s failed: %s", url, exc)
        return None


def _http_post_json(url: str, payload: dict, timeout: float) -> dict | None:
    """POST JSON; return parsed response dict or None on error."""
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        logger.debug("HTTP POST %s failed: %s", url, exc)
        return None


def is_ollama_running() -> bool:
    """Return True if the Ollama server responds on the default port."""
    result = _http_get_json(OLLAMA_TAGS_URL, CONNECT_TIMEOUT)
    return result is not None


def list_local_models() -> list[str]:
    """Return names of models already pulled to this machine."""
    data = _http_get_json(OLLAMA_TAGS_URL, CONNECT_TIMEOUT)
    if not data:
        return []
    return [m.get("name", "") for m in data.get("models", [])]


def select_model(available: list[str]) -> str | None:
    """Pick the best model from PREFERRED_MODELS that is locally available."""
    available_set = set(available)
    for preferred in PREFERRED_MODELS:
        # Ollama names can be "qwen3:4b" or "qwen3:4b-instruct-…"
        for name in available_set:
            if name.startswith(preferred.split(":")[0]):
                return name
    return available[0] if available else None


# ---------------------------------------------------------------------------
# System prompt — sets the companion's personality
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = (
    "You are Shubh Companion, a smart personal AI assistant living on the user's Windows desktop. "
    "You can open apps and websites, search the web, play music on YouTube or Spotify, "
    "see the screen when asked, control volume and media, take screenshots, "
    "search files, set reminders, and answer questions. Commands for those actions run automatically, "
    "so do not claim you cannot do them. Never say you opened, searched, or changed something "
    "unless that action really ran. If a user asks for an action you did not run, ask them to "
    "repeat it in a simple command like 'open notepad'. "
    "Give a full, useful answer in 2 to 4 short sentences. Do not stop after two words. "
    "Never end with a teaser like 'want to know more?' or 'should I continue'; just answer. "
    "Reply in plain text that sounds natural when spoken aloud. "
    "Do not use markdown, bullet lists, or emojis. "
    "When you do not know something, say so briefly and offer to search the web."
)


# ---------------------------------------------------------------------------
# AiBrain — the main class used by the UI
# ---------------------------------------------------------------------------

class AiBrain:
    """Manages conversation state and dispatches inference to a background thread.

    Usage::

        brain = AiBrain(config, memory=mem_engine)
        brain.start()

        def on_response(text, error):
            ...

        brain.send_message("Hello!", callback=on_response)
        brain.stop()
    """

    def __init__(self, config=None, memory=None) -> None:
        self._config = config
        self._memory = memory   # MemoryEngine | None
        self._ollama_base = (
            str(config.get("ai.ollama_base", OLLAMA_BASE)).rstrip("/")
            if config is not None
            else OLLAMA_BASE
        )
        self._model: str | None = None
        self._context: list[dict] = []
        self._lock = threading.Lock()
        self._running = False
        self.status: str = "idle"
        self._app_hint:     str = ""
        self._app_category: str = ""
        self._app_process:  str = ""
        self._app_title:    str = ""

    def _pick_model(self, available: list[str]) -> str | None:
        pinned: str | None = None
        if self._config is not None:
            pinned = self._config.get("ai.preferred_model")
        if pinned:
            for name in available:
                if name == pinned or name.startswith(pinned.split(":")[0]):
                    return name
        return select_model(available)

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Detect Ollama and select a model in a background thread."""
        self._running = True
        threading.Thread(target=self._init_model, daemon=True, name="ai-init").start()

    def stop(self) -> None:
        self._running = False

    def _init_model(self) -> None:
        tags_url = f"{self._ollama_base}/api/tags"
        data = _http_get_json(tags_url, CONNECT_TIMEOUT)
        if data is None:
            logger.warning(
                "Ollama is not running on %s. AI features will be unavailable "
                "until Ollama is started. Install from https://ollama.com",
                self._ollama_base,
            )
            self.status = "offline"
            return

        available = [m.get("name", "") for m in data.get("models", [])]
        logger.info("Ollama running. Available models: %s", available)

        if not available:
            logger.warning(
                "Ollama is running but no models are pulled. "
                "Run: ollama pull qwen2.5:3b  (or any model from PREFERRED_MODELS)"
            )
            self.status = "offline"
            return

        self._model = self._pick_model(available)
        self.status = "ready"
        logger.info("AI brain ready with model: %s", self._model)

    # ------------------------------------------------------------------
    # Conversation
    # ------------------------------------------------------------------

    def send_message(
        self,
        user_text: str,
        *,
        callback: Callable[[str, str | None], None],
    ) -> None:
        """Send a user message; call callback(response_text, error_str) when done.

        Runs in a background thread — never blocks the UI.
        """
        if not user_text.strip():
            return
        threading.Thread(
            target=self._infer,
            args=(user_text.strip(), callback),
            daemon=True,
            name="ai-infer",
        ).start()

    def _infer(self, user_text: str, callback: Callable[[str, str | None], None]) -> None:
        if self.status == "offline" or self._model is None:
            # Re-check in case Ollama started after app launch
            data = _http_get_json(f"{self._ollama_base}/api/tags", CONNECT_TIMEOUT)
            if data is not None:
                available = [m.get("name", "") for m in data.get("models", [])]
                if available:
                    self._model = self._pick_model(available)
                    self.status = "ready"

        if self.status != "ready" or self._model is None:
            callback(
                "",
                "Ollama is not available. Please install Ollama and pull a model, "
                "then restart the companion. (https://ollama.com)",
            )
            return

        with self._lock:
            self.status = "thinking"
            # Append user turn
            self._context.append({"role": "user", "content": user_text})
            # Trim context to cap
            max_turns = int(self._config.get("ai.max_context_turns", MAX_CONTEXT_TURNS)) if self._config else MAX_CONTEXT_TURNS
            max_messages = max_turns * 2
            if len(self._context) > max_messages:
                self._context = self._context[-max_messages:]

            # Build system prompt — inject persistent memory context if available
            system_content = SYSTEM_PROMPT
            if self._memory is not None:
                mem_ctx = self._memory.get_context_for_prompt(
                    self._memory.session_id, recent_turns=4
                )
                if mem_ctx.strip():
                    system_content = SYSTEM_PROMPT + "\n\n" + mem_ctx
            # Inject active-app context hint
            if self._app_hint:
                activity = self._app_hint
                if self._app_process:
                    activity += f" Active app: {self._app_process}"
                    if self._app_title:
                        activity += f" (window title: '{self._app_title}')"
                system_content += f"\n\nCurrent user activity: {activity}"

            messages = [{"role": "system", "content": system_content}] + list(self._context)

        # Persist user message to memory
        if self._memory is not None:
            try:
                self._memory.add_message(self._memory.session_id, "user", user_text)
            except Exception as exc:
                logger.warning("Failed to save user message to memory: %s", exc)
        payload = {
            "model": self._model,
            "messages": messages,
            "stream": False,
            "keep_alive": str(self._config.get("ai.keep_alive", "5m")) if self._config else "5m",
            "options": {
                "num_predict": int(self._config.get("ai.num_predict", 512)) if self._config else 512,
                "temperature": float(self._config.get("ai.temperature", 0.7)) if self._config else 0.7,
            },
        }

        logger.debug("Sending to Ollama: %s chars", len(user_text))
        result = _http_post_json(f"{self._ollama_base}/api/chat", payload, INFERENCE_TIMEOUT)

        with self._lock:
            self.status = "ready"

        if result is None:
            callback("", "No response from Ollama. Is it still running?")
            return

        try:
            assistant_text: str = result["message"]["content"]
        except (KeyError, TypeError) as exc:
            logger.error("Unexpected Ollama response format: %s — %s", result, exc)
            callback("", f"Unexpected response format from Ollama: {exc}")
            return

        with self._lock:
            self._context.append({"role": "assistant", "content": assistant_text})

        # Persist assistant response to memory
        if self._memory is not None:
            try:
                self._memory.add_message(
                    self._memory.session_id, "assistant", assistant_text
                )
            except Exception as exc:
                logger.warning("Failed to save assistant message to memory: %s", exc)

        logger.debug("AI response: %d chars", len(assistant_text))
        callback(assistant_text, None)

    # ------------------------------------------------------------------
    # Context management
    # ------------------------------------------------------------------

    def clear_context(self) -> None:
        """Erase the current conversation history."""
        with self._lock:
            self._context.clear()
        logger.info("Conversation context cleared.")

    def set_app_context(self, hint: str, category: str, process: str = "", title: str = "") -> None:
        """Update the active-app context hint injected into the next prompt."""
        with self._lock:
            self._app_hint     = hint
            self._app_category = category
            self._app_process  = process
            self._app_title    = title

    @property
    def model_name(self) -> str:
        return self._model or "none"

    @property
    def context_length(self) -> int:
        return len(self._context)

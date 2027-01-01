"""Screen Awareness — Phase 9.

Responsibilities (Module 4 per PRD §15.2):
- Capture the screen on demand (mss, fallback to PIL.ImageGrab).
- Analyse the captured image with a local vision model through Ollama.
- Optional periodic analysis at a configurable interval (default OFF).
- Privacy controls: enable/disable, pause, excluded private apps.
- Never write screenshots to disk unless the caller explicitly saves them.
- Never send images to external services — local Ollama only.

Design decisions (TD-014):
- mss (MIT) for fast capture; Pillow for JPEG encoding/resize.
- Vision model preference: moondream (~1.8 GB) then llava variants, so the
  model fits alongside qwen2.5:3b within 6 GB VRAM.
- Inference runs in a background daemon thread and reports through a callback.
- Excluded apps come from privacy.excluded_apps (substring match on the
  lowercase foreground process name).
"""

from __future__ import annotations

import base64
import io
import logging
import threading
import time
import urllib.request
import json
from typing import Callable

logger = logging.getLogger("companion.screen_awareness")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

OLLAMA_BASE = "http://127.0.0.1:11434"
OLLAMA_GENERATE_URL = f"{OLLAMA_BASE}/api/generate"
OLLAMA_TAGS_URL = f"{OLLAMA_BASE}/api/tags"

# Vision models in priority order (first locally available wins).
# moondream is small (~1.8 GB) and fits beside qwen2.5:3b on 6 GB VRAM.
VISION_MODELS = [
    "moondream",
    "moondream:latest",
    "llava:7b",
    "llava",
    "llava:13b",
]

DEFAULT_QUESTION = (
    "In one or two short sentences, say what the user is doing on this screen. "
    "Mention the app, the main content, and anything important like errors or text."
)

CAPTURE_TIMEOUT = 3
VISION_TIMEOUT = 180


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------

def _http_get_json(url: str, timeout: float) -> dict | None:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        logger.debug("HTTP GET %s failed: %s", url, exc)
        return None


def _http_post_json(url: str, payload: dict, timeout: float) -> dict | None:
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


def list_local_models() -> list[str]:
    data = _http_get_json(OLLAMA_TAGS_URL, CAPTURE_TIMEOUT)
    if not data:
        return []
    return [m.get("name", "") for m in data.get("models", [])]


def select_vision_model(available: list[str], preferred: str | None = None) -> str | None:
    """Pick the best locally available vision model."""
    if preferred:
        for name in available:
            if name == preferred or name.startswith(preferred.split(":")[0]):
                return name
    for pref in VISION_MODELS:
        for name in available:
            if name == pref or name.startswith(pref.split(":")[0] + ":"):
                return name
    return None


def capture_screen(
    monitor: int = 1,
    quality: int = 70,
    max_width: int = 1280,
) -> str:
    """Capture a monitor and return a base64-encoded JPEG string.

    Uses mss first, then falls back to PIL.ImageGrab. The image is kept in
    memory only — nothing is written to disk.

    Raises RuntimeError if capture fails.
    """
    from PIL import Image

    img: Image.Image | None = None

    try:
        import mss

        mss_cls = getattr(mss, "MSS", None) or mss.mss
        with mss_cls() as sct:
            monitors = sct.monitors
            idx = monitor if 0 <= monitor < len(monitors) else 1
            shot = sct.grab(monitors[idx])
            img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
    except Exception as exc:
        logger.debug("mss capture failed (%s); falling back to ImageGrab.", exc)
        try:
            from PIL import ImageGrab

            img = ImageGrab.grab(all_screens=True)
            if img.mode != "RGB":
                img = img.convert("RGB")
        except Exception as exc2:
            raise RuntimeError(f"Screen capture failed: {exc2}") from exc2

    if img is None:
        raise RuntimeError("Screen capture returned no image.")

    # Downscale large screens to keep the vision prompt small and fast.
    if img.width > max_width:
        ratio = max_width / float(img.width)
        img = img.resize((max_width, max(1, int(img.height * ratio))))

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=quality)
    return base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# ScreenAwareness
# ---------------------------------------------------------------------------

class ScreenAwareness:
    """Screen capture + local vision analysis with privacy controls.

    Usage::

        screen = ScreenAwareness(config, app_awareness=awareness)
        screen.start()

        def on_result(text, error):
            ...

        screen.analyse("What is on my screen?", callback=on_result)
        screen.stop()
    """

    def __init__(self, config=None, app_awareness=None) -> None:
        self._config = config
        self._app_awareness = app_awareness

        self._enabled = bool(config.get("privacy.screen_awareness_enabled", False)) if config else False
        self._paused = False
        self._periodic = bool(config.get("screen_awareness.periodic_analysis", False)) if config else False
        self._interval = float(config.get("screen_awareness.interval_sec", 60)) if config else 60.0
        self._quality = int(config.get("screen_awareness.jpeg_quality", 70)) if config else 70
        if config is not None:
            excluded = config.get("privacy.excluded_apps", []) or []
            self._excluded: list[str] = [str(a).lower() for a in excluded]
            self._preferred_model = config.get("screen_awareness.vision_model", "moondream")
        else:
            self._excluded = []
            self._preferred_model = "moondream"

        self._ollama_base = (
            str(config.get("ai.ollama_base", OLLAMA_BASE)).rstrip("/")
            if config is not None
            else OLLAMA_BASE
        )
        self._model: str | None = None
        self._running = False
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self._busy = False

        # Called with (answer_text, error_or_None) after analysis.
        self.on_analysis: Callable[[str, str | None], None] | None = None
        # Called when a periodic analysis finishes (same signature).
        self.on_periodic_analysis: Callable[[str, str | None], None] | None = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        self._running = True
        if self._periodic and self._enabled and not self._paused:
            self._thread = threading.Thread(
                target=self._periodic_loop, daemon=True, name="screen-periodic"
            )
            self._thread.start()
            logger.info(
                "Screen awareness periodic analysis started (every %.0f s).", self._interval
            )
        else:
            logger.info(
                "Screen awareness ready (on-demand only; enabled=%s, periodic=%s).",
                self._enabled, self._periodic,
            )

    def stop(self) -> None:
        self._running = False

    # ------------------------------------------------------------------
    # State / privacy controls
    # ------------------------------------------------------------------

    @property
    def enabled(self) -> bool:
        return self._enabled

    @property
    def paused(self) -> bool:
        return self._paused

    @property
    def model_name(self) -> str | None:
        return self._model

    def set_enabled(self, enabled: bool) -> None:
        with self._lock:
            self._enabled = bool(enabled)
        if self._config is not None:
            self._config.set("privacy.screen_awareness_enabled", bool(enabled))
        logger.info("Screen awareness %s.", "enabled" if enabled else "disabled")
        if enabled and self._periodic and not self._paused and self._running and self._thread is None:
            self._thread = threading.Thread(
                target=self._periodic_loop, daemon=True, name="screen-periodic"
            )
            self._thread.start()

    def set_paused(self, paused: bool) -> None:
        with self._lock:
            self._paused = bool(paused)
        logger.info("Screen awareness %s.", "paused" if paused else "resumed")

    def toggle_paused(self) -> bool:
        self.set_paused(not self._paused)
        return self._paused

    def is_app_excluded(self, process_name: str | None = None) -> bool:
        """Return True if the current (or given) app is in privacy.excluded_apps."""
        if not self._excluded:
            return False
        proc = process_name
        if proc is None and self._app_awareness is not None:
            try:
                proc = self._app_awareness.current_process
            except Exception:
                proc = ""
        proc = (proc or "").lower()
        if not proc:
            return False
        return any(fragment in proc for fragment in self._excluded if fragment)

    def can_capture(self) -> tuple[bool, str]:
        """Return (allowed, reason) based on enable/pause/exclusion state."""
        if not self._enabled:
            return False, (
                "Screen awareness is off. Enable it from the right-click menu "
                "or the chat panel first."
            )
        if self._paused:
            return False, "Screen awareness is paused. Resume it before analysing."
        if self.is_app_excluded():
            return False, (
                "The current app is in your private exclusions list, so screen "
                "capture is blocked."
            )
        return True, ""

    def status_text(self) -> str:
        """Short visible status string for the chat panel."""
        if not self._enabled:
            return "screen: off"
        if self._paused:
            return "screen: paused"
        return "screen: on"

    # ------------------------------------------------------------------
    # Vision model
    # ------------------------------------------------------------------

    def _resolve_model(self) -> str | None:
        data = _http_get_json(f"{self._ollama_base}/api/tags", CAPTURE_TIMEOUT)
        available = [m.get("name", "") for m in data.get("models", [])] if data else []
        if not available:
            return None
        model = select_vision_model(available, preferred=self._preferred_model)
        if model:
            self._model = model
        return model

    # ------------------------------------------------------------------
    # Capture + analysis
    # ------------------------------------------------------------------

    def capture(self) -> str:
        """Capture the screen respecting privacy controls. Raises on block/failure."""
        allowed, reason = self.can_capture()
        if not allowed:
            raise RuntimeError(reason)
        return capture_screen(quality=self._quality)

    def analyse(
        self,
        question: str = "",
        *,
        callback: Callable[[str, str | None], None] | None = None,
        force: bool = False,
    ) -> None:
        """Capture and analyse the screen in a background thread.

        ``force`` bypasses the enabled/paused check for explicit manual
        triggers from the UI while still respecting excluded private apps.
        """
        cb = callback or self.on_analysis
        question = (question or "").strip() or DEFAULT_QUESTION

        if not force:
            allowed, reason = self.can_capture()
            if not allowed:
                if cb:
                    cb("", reason)
                return
        elif self.is_app_excluded():
            if cb:
                cb("", "The current app is in your private exclusions list, so screen capture is blocked.")
            return

        with self._lock:
            if self._busy:
                if cb:
                    cb("", "Already analysing the screen. Please wait a moment.")
                return
            self._busy = True

        threading.Thread(
            target=self._analyse_worker,
            args=(question, cb),
            daemon=True,
            name="screen-analysis",
        ).start()

    def _analyse_worker(
        self,
        question: str,
        callback: Callable[[str, str | None], None] | None,
    ) -> None:
        try:
            image_b64 = capture_screen(quality=self._quality)
        except Exception as exc:
            with self._lock:
                self._busy = False
            logger.warning("Screen capture failed: %s", exc)
            if callback:
                callback("", f"Screen capture failed: {exc}")
            return

        model = self._resolve_model()
        if not model:
            with self._lock:
                self._busy = False
            if callback:
                callback(
                    "",
                    "No local vision model found. Run: ollama pull moondream",
                )
            return

        prompt = question
        # Give the small vision model the active app and window title so the
        # answer names what the user is doing, not just random shapes.
        ctx_parts: list[str] = []
        if self._app_awareness is not None:
            try:
                info = self._app_awareness.get_info()
                proc = info.get("process") or ""
                title = info.get("title") or ""
                label = info.get("label") or ""
                if proc:
                    ctx_parts.append(
                        f"The active app is {proc} ({label}) with window title '{title}'."
                    )
            except Exception:
                pass
        ctx_parts.append(f"User question: {question}")
        ctx_parts.append(
            "Look at the screenshot and answer in one or two short spoken sentences. "
            "Describe what the user is doing, what app or page is open, and the main content."
        )
        prompt = " ".join(ctx_parts)

        payload = {
            "model": model,
            "prompt": prompt,
            "images": [image_b64],
            "stream": False,
            "options": {
                "num_predict": 256,
                "temperature": 0.2,
            },
        }
        logger.info("Analysing screen with vision model %s", model)
        generate_url = f"{self._ollama_base}/api/generate"
        result = _http_post_json(generate_url, payload, VISION_TIMEOUT)

        with self._lock:
            self._busy = False

        if result is None:
            if callback:
                callback("", "No response from the vision model. Is Ollama running?")
            return

        answer = (result.get("response") or "").strip()
        if not answer:
            # Some small vision models occasionally return an empty answer for
            # certain phrasings. Retry once with a simpler prompt.
            logger.info("Vision model returned empty response; retrying once.")
            retry_payload = dict(payload)
            retry_payload["prompt"] = "Describe what is in this image in one short sentence."
            retry = _http_post_json(generate_url, retry_payload, VISION_TIMEOUT)
            if retry:
                answer = (retry.get("response") or "").strip()
        if not answer:
            if callback:
                callback("", "The vision model returned an empty response.")
            return

        logger.debug("Vision response: %d chars", len(answer))

        # Make sure the reply says which app is active; small vision models
        # often skip it, and the user explicitly asks "what am I doing".
        if ctx_parts and self._app_awareness is not None:
            try:
                info = self._app_awareness.get_info()
                proc = (info.get("process") or "").strip()
                title = (info.get("title") or "").strip()
                if proc and proc.lower() not in answer.lower():
                    label = proc[:1].upper() + proc[1:]
                    prefix = f"You are using {label}"
                    if title:
                        prefix += f" (window: {title})"
                    answer = f"{prefix}. {answer}"
            except Exception:
                pass

        if callback:
            callback(answer, None)

    # ------------------------------------------------------------------
    # Periodic analysis (default OFF)
    # ------------------------------------------------------------------

    def _periodic_loop(self) -> None:
        while self._running:
            time.sleep(self._interval)
            if not self._running:
                return
            if not self._enabled or self._paused:
                continue
            if self.is_app_excluded():
                logger.debug("Periodic screen analysis skipped: excluded app.")
                continue
            with self._lock:
                if self._busy:
                    continue
                self._busy = True
            # Run inline in this thread; reset busy through worker completion.
            try:
                # Release the pre-set busy only inside _analyse_worker? Simpler:
                self._busy = False
                self._periodic_single()
            except Exception as exc:
                with self._lock:
                    self._busy = False
                logger.warning("Periodic screen analysis error: %s", exc)

    def _periodic_single(self) -> None:
        cb = self.on_periodic_analysis
        if cb is None:
            return
        # Delegate to the normal worker, which manages the busy flag.
        with self._lock:
            if self._busy:
                return
            self._busy = True
        self._analyse_worker(DEFAULT_QUESTION, cb)

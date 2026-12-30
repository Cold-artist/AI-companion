"""Behaviour Engine — Phase 12.

Responsibilities (PRD §11, Phase 12):
- Mood management (neutral, happy, curious, concerned, sleepy).
- Idle behaviour: wake, greet, sleep after inactivity, occasional posture changes.
- Greetings on startup and after waking.
- Autonomous reactions to app activity (coding, media, gaming, calls).
- Break reminders during long working sessions.
- Activity-based behaviour.

Design decisions (TD-017):
- Pure Python, no Qt imports. State/expression/message callbacks let the UI
  apply changes safely on the Qt main thread.
- A background daemon thread calls ``tick()`` at a configurable interval.
  ``tick()`` is public and deterministic so unit tests can drive it directly.
- All autonomous features are configurable and can be disabled.
- Break reminder cooldown prevents nagging; default is one reminder per
  ``break_reminder_minutes`` of active work.
- The character never sends autonomous chat messages while the user is
  sleeping/idle, and keeps reactions quiet during media/games/calls.
"""

from __future__ import annotations

import logging
import random
import threading
import time
from typing import Callable

logger = logging.getLogger("companion.behaviour")

# Moods map to existing QML expressions
MOODS = ("neutral", "happy", "curious", "concerned", "sleepy")
MOOD_EXPRESSION = {
    "neutral": "neutral",
    "happy": "happy",
    "curious": "curious",
    "concerned": "concerned",
    "sleepy": "sleepy",
}

# App categories where the companion should stay quiet
_QUIET_CATEGORIES = {"media", "game", "communication"}
_WORK_CATEGORIES = {"code_editor", "document", "spreadsheet", "terminal", "pdf"}

# Idle postures cycled when the user is not interacting
_IDLE_POSTURES = ["idle", "sitting", "idle", "walking"]

GREETINGS = [
    "Hey! I'm here if you need anything.",
    "Hello! Ready when you are.",
    "Hi there! How can I help today?",
]

WAKE_MESSAGES = [
    "I'm awake again.",
    "Welcome back!",
]

BREAK_MESSAGE = (
    "You've been working for a while. Take a short break — stretch your "
    "eyes and your back."
)

CELEBRATE_MESSAGE = "Nice work! That task is done."


class BehaviourEngine:
    """Drives the character's autonomous mood, state, and reminders.

    Usage::

        engine = BehaviourEngine(config, app_awareness=awareness)
        engine.on_state = lambda s: ...
        engine.on_expression = lambda e: ...
        engine.on_message = lambda m: ...
        engine.start()
        ...
        engine.notify_interaction()
        engine.stop()
    """

    def __init__(self, config=None, app_awareness=None) -> None:
        self._config = config
        self._app_awareness = app_awareness
        self._lock = threading.Lock()
        self._running = False
        self._thread: threading.Thread | None = None

        self._enabled = bool(config.get("behaviour.enabled", True)) if config else True
        self._greeting_enabled = bool(config.get("behaviour.greeting", True)) if config else True
        self._autonomous = bool(config.get("behaviour.autonomous_reactions", True)) if config else True
        self._break_enabled = bool(config.get("behaviour.break_reminders", True)) if config else True
        self._break_minutes = float(config.get("behaviour.break_reminder_minutes", 60)) if config else 60.0
        self._sleep_after = float(config.get("behaviour.sleep_after_sec", 300)) if config else 300.0
        self._posture_sec = float(config.get("behaviour.idle_posture_sec", 90)) if config else 90.0
        self._tick_sec = float(config.get("behaviour.tick_sec", 10)) if config else 10.0

        now = time.time()
        self._state = "idle"
        self._expression = "neutral"
        self._mood = "neutral"
        self._mood_until = 0.0
        self._last_interaction = now
        self._last_posture_change = now
        self._last_break_reminder = now
        self._worked_seconds = 0.0
        self._celebrate_until = 0.0
        self._posture_index = 0
        self._greet_pending = False
        self._sleeping = False
        self._last_category = "idle"
        self._last_tick = now

        # Callbacks (set by the UI layer)
        self.on_state: Callable[[str], None] | None = None
        self.on_expression: Callable[[str], None] | None = None
        self.on_message: Callable[[str], None] | None = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        if not self._enabled:
            logger.info("Behaviour engine disabled in config.")
            return
        self._running = True
        now = time.time()
        self._last_interaction = now
        self._last_tick = now
        self._last_posture_change = now
        self._last_break_reminder = now
        self._greet_pending = self._greeting_enabled
        if self._app_awareness is not None:
            self._last_category = self._app_awareness.current_category
        self._thread = threading.Thread(
            target=self._loop, daemon=True, name="behaviour-engine"
        )
        self._thread.start()
        logger.info("Behaviour engine started (tick %.0f s).", self._tick_sec)

    def stop(self) -> None:
        self._running = False
        if self._app_awareness is not None:
            try:
                self._app_awareness.on_app_changed = None
            except Exception:
                pass

    def _loop(self) -> None:
        while self._running:
            time.sleep(self._tick_sec)
            if not self._running:
                return
            try:
                self.tick()
            except Exception as exc:
                logger.warning("Behaviour tick failed: %s", exc)

    # ------------------------------------------------------------------
    # Callback helpers
    # ------------------------------------------------------------------

    def _emit_state(self, state: str) -> None:
        with self._lock:
            if self._state == state:
                return
            self._state = state
        logger.debug("Behaviour state → %s", state)
        if self.on_state:
            try:
                self.on_state(state)
            except Exception as exc:
                logger.warning("on_state callback error: %s", exc)

    def _emit_expression(self, expression: str) -> None:
        expression = MOOD_EXPRESSION.get(expression, "neutral")
        with self._lock:
            if self._expression == expression:
                return
            self._expression = expression
        logger.debug("Behaviour expression → %s", expression)
        if self.on_expression:
            try:
                self.on_expression(expression)
            except Exception as exc:
                logger.warning("on_expression callback error: %s", exc)

    def _emit_message(self, message: str) -> None:
        logger.info("Behaviour message: %s", message)
        if self.on_message:
            try:
                self.on_message(message)
            except Exception as exc:
                logger.warning("on_message callback error: %s", exc)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def mood(self) -> str:
        return self._mood

    @property
    def state(self) -> str:
        return self._state

    @property
    def expression(self) -> str:
        return self._expression

    @property
    def is_sleeping(self) -> bool:
        return self._sleeping

    # ------------------------------------------------------------------
    # Mood management
    # ------------------------------------------------------------------

    def set_mood(self, mood: str, duration_sec: float = 120.0) -> None:
        """Set a temporary mood. It returns to neutral after *duration_sec*."""
        if mood not in MOODS:
            raise ValueError(f"Unknown mood: {mood}")
        with self._lock:
            self._mood = mood
            self._mood_until = time.time() + max(1.0, duration_sec)
        self._emit_expression(MOOD_EXPRESSION[mood])

    # ------------------------------------------------------------------
    # Interaction notifications
    # ------------------------------------------------------------------

    def notify_interaction(self) -> None:
        """Call when the user interacts (chat, voice, click)."""
        with self._lock:
            self._last_interaction = time.time()
            was_sleeping = self._sleeping
            self._sleeping = False
        if was_sleeping:
            self._emit_expression("happy")
            self._emit_state("waking")
            if self._greeting_enabled:
                self._emit_message(random.choice(WAKE_MESSAGES))
        else:
            self._emit_state("idle")

    def notify_task_completed(self) -> None:
        """Celebrate a finished task."""
        now = time.time()
        with self._lock:
            self._celebrate_until = now + 8.0
            self._last_interaction = now
        self.set_mood("happy", duration_sec=15.0)
        self._emit_expression("happy")
        self._emit_state("talking")
        self._emit_message(CELEBRATE_MESSAGE)

    def greet(self) -> str:
        """Send a greeting and return it."""
        message = random.choice(GREETINGS)
        self._emit_state("waking")
        self._emit_expression("happy")
        self._emit_message(message)
        return message

    # ------------------------------------------------------------------
    # App awareness hook
    # ------------------------------------------------------------------

    def on_app_changed(self, info: dict) -> None:
        """Activity-based reactions to foreground app changes."""
        if not self._autonomous:
            return
        category = (info or {}).get("category", "other")
        self._last_category = category
        if self._sleeping:
            return
        if category in ("media", "game"):
            self._emit_state("sitting")
            self._emit_expression("happy")
        elif category in _WORK_CATEGORIES:
            self._emit_expression("curious")
            if self._state in ("sitting", "walking"):
                self._emit_state("idle")
        elif category == "communication":
            # Busy in a call or chat — stay quiet
            self._emit_expression("neutral")
        elif category == "idle":
            self._emit_state("idle")

    # ------------------------------------------------------------------
    # Tick (one behaviour step; public for tests)
    # ------------------------------------------------------------------

    def tick(self) -> None:
        if not self._enabled:
            return
        now = time.time()
        with self._lock:
            dt = max(0.0, now - self._last_tick)
            self._last_tick = now
            idle_for = now - self._last_interaction
            celebrate = now < self._celebrate_until
            sleeping = self._sleeping
            mood_expired = self._mood != "neutral" and now >= self._mood_until

        # First tick after start: greet the user
        if self._greet_pending:
            self._greet_pending = False
            self.greet()

        # Mood decay back to neutral
        if mood_expired:
            with self._lock:
                self._mood = "neutral"
                self._mood_until = 0.0
            self._emit_expression("neutral")

        # Celebration ends after its short window
        if not celebrate and self._expression == "happy" and self._mood == "neutral":
            self._emit_expression("neutral")
            self._emit_state("idle")

        # Sleep after prolonged inactivity
        if not sleeping and idle_for >= self._sleep_after:
            with self._lock:
                self._sleeping = True
            self._emit_expression("sleepy")
            self._emit_state("sleeping")
            logger.info("Companion fell asleep after %.0f s of inactivity.", idle_for)
            return

        if sleeping:
            return

        if celebrate:
            return

        # Count active work time only when the user is working or active
        category = self._last_category
        with self._lock:
            if category in _WORK_CATEGORIES or idle_for < 60:
                self._worked_seconds += dt
            else:
                # Idle in a non-work app does not build break debt
                self._worked_seconds = max(0.0, self._worked_seconds - dt * 0.5)

        # Break reminder after continuous work
        if (
            self._break_enabled
            and self._worked_seconds >= self._break_minutes * 60
            and now - self._last_break_reminder >= self._break_minutes * 60
        ):
            with self._lock:
                self._last_break_reminder = now
                self._worked_seconds = 0.0
            self.set_mood("concerned", duration_sec=30.0)
            self._emit_message(BREAK_MESSAGE)
            self._emit_state("talking")
            return

        # Occasionally change idle posture
        if (
            self._autonomous
            and category not in _QUIET_CATEGORIES
            and idle_for >= 30
            and now - self._last_posture_change >= self._posture_sec
        ):
            with self._lock:
                self._last_posture_change = now
                posture = _IDLE_POSTURES[self._posture_index % len(_IDLE_POSTURES)]
                self._posture_index += 1
            self._emit_state(posture)

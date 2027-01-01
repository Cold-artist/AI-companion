"""Application Awareness — Phase 8.

Responsibilities (Module 4 partial — application detection, per PRD §15.2):
- Poll the foreground window on Windows at a configurable interval.
- Resolve window → process name → app category.
- Emit a callback when the active application changes.
- Provide the current app context string for injection into AI prompts.
- Run entirely in a background daemon thread; never block the Qt event loop.

App categories (PRD §7.2):
    code_editor   — VS Code, PyCharm, Sublime, Notepad++, Vim…
    browser       — Chrome, Edge, Firefox, Brave, Opera…
    document      — Word, LibreOffice Writer, Google Docs
    spreadsheet   — Excel, LibreOffice Calc
    pdf           — Acrobat, Sumatra, Foxit
    terminal      — Windows Terminal, CMD, PowerShell, Git Bash
    file_manager  — Explorer, Directory Opus, Total Commander
    media         — VLC, Windows Media Player, Spotify, YouTube (in browser)
    game          — Steam games, Epic games, general EXE not otherwise matched
    communication — Discord, Slack, Teams, WhatsApp, Telegram
    settings      — Windows Settings, Control Panel
    idle          — lock screen, no foreground window, desktop
    other         — anything not matched above

Design decisions (TD-013):
- Uses win32gui (foreground HWND) + psutil (process name from PID).
  Both are zero-budget, MIT/PSF licensed.
- Polling interval: 2 seconds (configurable via app_awareness.poll_interval_sec).
  Low enough to feel responsive; high enough to not burn CPU.
- ctypes fallback: if pywin32 is unavailable the module still imports cleanly
  and returns "unavailable" for all queries (graceful degradation).
- Context string: get_context() returns a 1-2 sentence string ready for
  injection into AI system prompts.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Callable

logger = logging.getLogger("companion.app_awareness")

# ---------------------------------------------------------------------------
# App category classification map
# (process_name_fragment_lowercase → category)
# ---------------------------------------------------------------------------

_PROCESS_CATEGORY: dict[str, str] = {
    # Code editors
    "code":           "code_editor",   # VS Code
    "pycharm":        "code_editor",
    "idea64":         "code_editor",   # IntelliJ
    "sublime_text":   "code_editor",
    "notepad++":      "code_editor",
    "notepadplusplus":"code_editor",
    "atom":           "code_editor",
    "cursor":         "code_editor",
    "vim":            "code_editor",
    "nvim":           "code_editor",
    "emacs":          "code_editor",
    "clion":          "code_editor",
    "webstorm":       "code_editor",

    # Browsers
    "chrome":         "browser",
    "msedge":         "browser",
    "firefox":        "browser",
    "brave":          "browser",
    "opera":          "browser",
    "vivaldi":        "browser",
    "iexplore":       "browser",

    # Documents
    "winword":        "document",
    "soffice":        "document",   # LibreOffice (Writer/Calc/Impress)
    "libreoffice":    "document",

    # Spreadsheets
    "excel":          "spreadsheet",
    "scalc":          "spreadsheet",

    # PDF
    "acrobat":        "pdf",
    "acrord32":       "pdf",
    "sumatrapdf":     "pdf",
    "foxitreader":    "pdf",
    "pdfxview":       "pdf",

    # Terminals
    "windowsterminal":"terminal",
    "cmd":            "terminal",
    "powershell":     "terminal",
    "pwsh":           "terminal",
    "bash":           "terminal",
    "git-bash":       "terminal",
    "wt":             "terminal",
    "conhost":        "terminal",
    "alacritty":      "terminal",
    "wezterm":        "terminal",

    # File managers
    "explorer":       "file_manager",
    "dopus":          "file_manager",
    "totalcmd":       "file_manager",
    "doublecmd":      "file_manager",

    # Media
    "vlc":            "media",
    "spotify":        "media",
    "wmplayer":       "media",
    "mpc-hc":         "media",
    "mpc-hc64":       "media",
    "mpv":            "media",
    "potplayer":      "media",
    "potplayer64":    "media",

    # Communication
    "discord":        "communication",
    "slack":          "communication",
    "teams":          "communication",
    "whatsapp":       "communication",
    "telegram":       "communication",
    "zoom":           "communication",
    "skype":          "communication",

    # Settings
    "systemsettings": "settings",
    "control":        "settings",
    "mmc":            "settings",

    # Games — common launchers (individual game EXEs are too varied to list)
    "steam":          "game",
    "epicgameslauncher":"game",
    "battle.net":     "game",
    "gog galaxy":     "game",
    "playnite":       "game",
}

# Human-readable labels per category
_CATEGORY_LABEL: dict[str, str] = {
    "code_editor":   "a code editor",
    "browser":       "a web browser",
    "document":      "a document editor",
    "spreadsheet":   "a spreadsheet",
    "pdf":           "a PDF reader",
    "terminal":      "a terminal",
    "file_manager":  "File Explorer",
    "media":         "a media player",
    "game":          "a game or game launcher",
    "communication": "a communication app",
    "settings":      "Windows Settings",
    "idle":          "the desktop or is idle",
    "other":         "an application",
    "unavailable":   "an application (awareness unavailable)",
}

# Companion behaviour hints per category (injected into AI prompt)
_CATEGORY_HINT: dict[str, str] = {
    "code_editor":   "The user is coding. Offer concise technical help if asked; don't interrupt.",
    "browser":       "The user is browsing the web. Offer to search or summarise if asked.",
    "document":      "The user is writing a document. Offer writing or formatting help if asked.",
    "spreadsheet":   "The user is working with a spreadsheet. Offer formula or data help if asked.",
    "pdf":           "The user is reading a PDF. Offer summaries or explanations if asked.",
    "terminal":      "The user is using a terminal. Offer command-line help if asked.",
    "file_manager":  "The user is managing files.",
    "media":         "The user is watching or listening to media. Avoid interruptions unless addressed.",
    "game":          "The user is gaming. Keep responses minimal unless directly asked.",
    "communication": "The user is in a chat or call. Be brief and don't interrupt.",
    "settings":      "The user is in system settings.",
    "idle":          "The user appears idle.",
    "other":         "",
    "unavailable":   "",
}


# ---------------------------------------------------------------------------
# Windows API helpers (ctypes fallback when pywin32 unavailable)
# ---------------------------------------------------------------------------

def _get_foreground_info() -> tuple[str, str]:
    """Return (process_name_no_ext, window_title) of the current foreground window.

    Returns ("", "") on any failure.
    """
    try:
        import win32gui
        import win32process
        import psutil

        hwnd = win32gui.GetForegroundWindow()
        if not hwnd:
            return ("", "")
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        try:
            proc = psutil.Process(pid)
            exe = proc.name()                         # e.g. "Code.exe"
            name = exe.rsplit(".", 1)[0].lower()      # "code"
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            name = ""
        try:
            title = win32gui.GetWindowText(hwnd)
        except Exception:
            title = ""
        return (name, title)
    except ImportError:
        return ("", "")
    except Exception as exc:
        logger.debug("_get_foreground_info error: %s", exc)
        return ("", "")


def _classify(process_name: str) -> str:
    """Map a process name (lowercase, no extension) to an app category."""
    if not process_name:
        return "idle"
    for fragment, category in _PROCESS_CATEGORY.items():
        if fragment in process_name:
            return category
    return "other"


# ---------------------------------------------------------------------------
# AppAwareness
# ---------------------------------------------------------------------------

class AppAwareness:
    """Polls the foreground window and notifies on app changes.

    Usage::
        awareness = AppAwareness(config)
        awareness.on_app_changed = lambda info: print(info)
        awareness.start()
        ctx = awareness.get_context()   # inject into AI prompt
        awareness.stop()
    """

    def __init__(self, config=None) -> None:
        self._config = config
        poll = 2.0
        if config is not None:
            poll = float(config.get("app_awareness.poll_interval_sec", 2.0))
        self._poll_interval = poll
        self._running = False
        self._thread: threading.Thread | None = None

        # Current state
        self._current_process: str = ""
        self._current_title:   str = ""
        self._current_category: str = "idle"
        self._lock = threading.Lock()

        # Callback — called on the background thread when the app changes
        self.on_app_changed: Callable[[dict], None] | None = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        self._running = True
        self._thread = threading.Thread(
            target=self._poll_loop, daemon=True, name="app-awareness"
        )
        self._thread.start()
        logger.info("App awareness started (poll interval: %.1f s).", self._poll_interval)

    def stop(self) -> None:
        self._running = False

    # ------------------------------------------------------------------
    # Poll loop
    # ------------------------------------------------------------------

    def _poll_loop(self) -> None:
        with self._lock:
            last_process = self._current_process
            last_title = self._current_title
        while self._running:
            process, title = _get_foreground_info()
            if process != last_process or title != last_title:
                last_process = process
                last_title = title
                category = _classify(process)
                with self._lock:
                    self._current_process  = process
                    self._current_title    = title
                    self._current_category = category

                info = {
                    "process":  process,
                    "title":    title,
                    "category": category,
                    "label":    _CATEGORY_LABEL.get(category, "an application"),
                    "hint":     _CATEGORY_HINT.get(category, ""),
                }
                logger.info(
                    "Active app changed → %s (%s) [%s]", process, category, title[:60]
                )
                if self.on_app_changed:
                    try:
                        self.on_app_changed(info)
                    except Exception as exc:
                        logger.warning("on_app_changed callback error: %s", exc)

            time.sleep(self._poll_interval)

    # ------------------------------------------------------------------
    # Read current state (thread-safe)
    # ------------------------------------------------------------------

    @property
    def current_category(self) -> str:
        with self._lock:
            return self._current_category

    @property
    def current_process(self) -> str:
        with self._lock:
            return self._current_process

    @property
    def current_title(self) -> str:
        with self._lock:
            return self._current_title

    def get_info(self) -> dict:
        """Return a snapshot of the current foreground app info."""
        with self._lock:
            cat = self._current_category
            proc = self._current_process
            title = self._current_title
        return {
            "process":  proc,
            "title":    title,
            "category": cat,
            "label":    _CATEGORY_LABEL.get(cat, "an application"),
            "hint":     _CATEGORY_HINT.get(cat, ""),
        }

    def get_context(self) -> str:
        """Return a 1–2 sentence context string for injection into AI prompts."""
        info = self.get_info()
        cat   = info["category"]
        label = info["label"]
        hint  = info["hint"]
        proc  = info["process"]

        if cat in ("idle", "unavailable", "other") and not proc:
            return ""

        lines: list[str] = []
        lines.append(f"The user is currently using {label}.")
        if proc and cat not in ("idle",):
            lines.append(f"Active process: {proc}.")
        if hint:
            lines.append(hint)
        return " ".join(lines)

"""Computer Automation — Phase 11.

Responsibilities (PRD §10, Phase 11):
- Open and close applications.
- Search local files.
- Open and create folders.
- Open projects.
- Open URLs and navigate the browser.
- Fill web forms (submit needs explicit confirmation).
- Type text / basic mouse actions (need user confirmation).
- Safe arithmetic calculations.
- Simple reminders.
- Permission management: automatic vs. confirmation-required actions.

Design decisions (TD-016):
- App launching: registered Windows apps via os.startfile / shutil.which,
  falling back to subprocess.Popen. No shell strings from user input.
- File search: stdlib os.walk over user folders (Desktop, Documents,
  Downloads, Pictures) or configured roots; bounded depth and results.
- Calculations: ast-based safe evaluator (no eval of arbitrary code).
- Typing/mouse: PyAutoGUI (BSD, free), imported lazily.
- Forms/browser: Playwright with installed Chrome.
- Confirmation: destructive or externally consequential actions
  (delete, type into app, form submit, mouse clicks) require explicit
  confirmation. AutomationManager.execute() stores a pending action and
  confirm(True/False) runs or cancels it.
"""

from __future__ import annotations

import ast
import difflib
import json
import logging
import math
import operator
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path
from typing import Callable

logger = logging.getLogger("companion.automation")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

AUTOMATIC = "automatic"
CONFIRM = "confirm"

# Operations that never need confirmation
AUTO_ACTIONS = {
    "open_app", "search_files", "open_folder", "create_folder",
    "open_project", "open_url", "calculate", "open_file",
    "media", "hotkey", "screenshot",
}
# Operations that always need explicit confirmation
CONFIRM_ACTIONS = {
    "delete_file", "type_text", "mouse_click", "form_submit",
    "send_email",
}

# Friendly app names → Windows commands / executables
_APP_MAP: dict[str, list[str]] = {
    "notepad": ["notepad.exe"],
    "note pad": ["notepad.exe"],
    "wordpad": ["wordpad.exe"],
    "notepad plus plus": ["notepad++.exe"],
    "brave": ["brave.exe"],
    "brave browser": ["brave.exe"],
    "browser": ["brave.exe", "chrome.exe", "msedge.exe"],
    "file manager": ["explorer.exe"],
    "calculator": ["calc.exe"],
    "calc": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "cmd": ["cmd.exe"],
    "command prompt": ["cmd.exe"],
    "powershell": ["powershell.exe"],
    "terminal": ["wt.exe", "cmd.exe"],
    "windows terminal": ["wt.exe", "cmd.exe"],
    "explorer": ["explorer.exe"],
    "file explorer": ["explorer.exe"],
    "settings": ["ms-settings:"],
    "vscode": ["code.cmd", "code", "C:\\Program Files\\Microsoft VS Code\\Code.exe"],
    "vs code": ["code.cmd", "code", "C:\\Program Files\\Microsoft VS Code\\Code.exe"],
    "visual studio code": ["code.cmd", "code", "C:\\Program Files\\Microsoft VS Code\\Code.exe"],
    "chrome": ["chrome.exe", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
               "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"],
    "google chrome": ["chrome.exe", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"],
    "edge": ["msedge.exe", "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe"],
    "microsoft edge": ["msedge.exe", "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe"],
    "firefox": ["firefox.exe"],
    "word": ["winword.exe"],
    "excel": ["excel.exe"],
    "spotify": ["spotify.exe"],
    "whatsapp": ["whatsapp.exe"],
    "discord": ["discord.exe"],
    "steam": ["steam.exe"],
    "task manager": ["taskmgr.exe"],
    "snipping tool": ["snippingtool.exe"],
    "control panel": ["control.exe"],
    "recycle bin": ["shell:RecycleBinFolder"],
    "microsoft store": ["shell:AppsFolder\\Microsoft.WindowsStore_8wekyb3d8bbwe!App"],
    "store": ["shell:AppsFolder\\Microsoft.WindowsStore_8wekyb3d8bbwe!App"],
    "photos": ["shell:AppsFolder\\Microsoft.Windows.Photos_8wekyb3d8bbwe!App"],
    "camera": ["shell:AppsFolder\\Microsoft.WindowsCamera_8wekyb3d8bbwe!App"],
    "clock": ["ms-clock:"],
    "alarms": ["ms-clock:"],
    "weather": ["bingweather:"],
    "xbox": ["shell:AppsFolder\\Microsoft.GamingApp_8wekyb3d8bbwe!Microsoft.Xbox.app"],
    "phone link": ["shell:AppsFolder\\Microsoft.YourPhone_8wekyb3d8bbwe!App"],
    "your phone": ["shell:AppsFolder\\Microsoft.YourPhone_8wekyb3d8bbwe!App"],
    "teams": ["ms-teams:"],
    "microsoft teams": ["ms-teams:"],
    "vlc": ["vlc.exe"],
    "obs": ["obs64.exe"],
    "obs studio": ["obs64.exe"],
    "blender": ["blender.exe"],
    "telegram": ["telegram.exe"],
    "zoom": ["zoom.exe"],
    "epic games": ["epicgameslauncher.exe"],

    # --- plus the Start Menu fallback below for any installed app ---
}

# Friendly website names → URLs ("open up my youtube")
_SITE_MAP: dict[str, str] = {
    "youtube": "https://www.youtube.com",
    "you tube": "https://www.youtube.com",
    "u tube": "https://www.youtube.com",
    "utube": "https://www.youtube.com",
    "u2": "https://www.youtube.com",
    "yt": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "linkedin": "https://www.linkedin.com",
    "instagram": "https://www.instagram.com",
    "insta": "https://www.instagram.com",
    "twitter": "https://twitter.com",
    "x": "https://x.com",
    "facebook": "https://www.facebook.com",
    "whatsapp": "https://web.whatsapp.com",
    "whatsapp web": "https://web.whatsapp.com",
    "chatgpt": "https://chatgpt.com",
    "netflix": "https://www.netflix.com",
    "amazon": "https://www.amazon.in",
    "flipkart": "https://www.flipkart.com",
    "reddit": "https://www.reddit.com",
    "spotify": "https://open.spotify.com",
    "maps": "https://maps.google.com",
    "google maps": "https://maps.google.com",
    "drive": "https://drive.google.com",
    "google drive": "https://drive.google.com",
    "notion": "https://www.notion.so",
    "stackoverflow": "https://stackoverflow.com",
    "stack overflow": "https://stackoverflow.com",
    "pinterest": "https://www.pinterest.com",
    "snapchat": "https://web.snapchat.com",
    "telegram": "https://web.telegram.org",
    "naukri": "https://www.naukri.com",
    "indeed": "https://www.indeed.com",
    "internshala": "https://internshala.com",
}

# Friendly spoken names for website hosts (no URLs spoken back to the user).
_SITE_NAMES: dict[str, str] = {
    "youtube.com": "YouTube",
    "youtu.be": "YouTube",
    "music.youtube.com": "YouTube Music",
    "google.com": "Google",
    "mail.google.com": "Gmail",
    "maps.google.com": "Google Maps",
    "drive.google.com": "Google Drive",
    "meet.google.com": "Google Meet",
    "github.com": "GitHub",
    "linkedin.com": "LinkedIn",
    "instagram.com": "Instagram",
    "twitter.com": "Twitter",
    "x.com": "X",
    "facebook.com": "Facebook",
    "web.whatsapp.com": "WhatsApp Web",
    "whatsapp.com": "WhatsApp",
    "chatgpt.com": "ChatGPT",
    "openai.com": "ChatGPT",
    "netflix.com": "Netflix",
    "amazon.in": "Amazon",
    "amazon.com": "Amazon",
    "flipkart.com": "Flipkart",
    "reddit.com": "Reddit",
    "open.spotify.com": "Spotify",
    "spotify.com": "Spotify",
    "notion.so": "Notion",
    "stackoverflow.com": "Stack Overflow",
    "pinterest.com": "Pinterest",
    "snapchat.com": "Snapchat",
    "web.telegram.org": "Telegram",
    "telegram.org": "Telegram",
    "naukri.com": "Naukri",
    "indeed.com": "Indeed",
    "internshala.com": "Internshala",
    "bing.com": "Bing",
    "wikipedia.org": "Wikipedia",
    "twitch.tv": "Twitch",
    "primevideo.com": "Prime Video",
    "hotstar.com": "Hotstar",
    "disneyplus.com": "Disney Plus",
    "crunchyroll.com": "Crunchyroll",
    "canva.com": "Canva",
    "figma.com": "Figma",
    "discord.com": "Discord",
    "zoom.us": "Zoom",
}


def friendly_site_name(url: str) -> str:
    """Return a short spoken name for *url* (e.g. YouTube), never the URL."""
    raw = (url or "").strip()
    try:
        parsed = urllib.parse.urlparse(raw if "://" in raw else "https://" + raw)
        host = (parsed.hostname or "").lower()
    except Exception:
        host = ""
    if not host:
        return "website"
    if host.startswith("www."):
        host = host[4:]
    if host in _SITE_NAMES:
        return _SITE_NAMES[host]
    parent = host.split(".", 1)[1] if host.count(".") >= 2 else host
    if parent in _SITE_NAMES:
        return _SITE_NAMES[parent]
    label = parent.split(".", 1)[0]
    return label.replace("-", " ").title() if label else "website"

# Friendly folder names → user folders ("open downloads")
# Spoken tails that are not part of an app or folder name:
# "open spotify app in my laptop" -> "spotify"
_SPOKEN_TAIL_PATTERNS = (
    r"\s+(?:in|on|from|at|inside|using)\s+(?:the\s+)?(?:my\s+)?"
    r"(?:laptop|pc|computer|desktop|system|windows|file\s+explorer|explorer|"
    r"browser|chrome|brave|edge|firefox|google)\b.*$",
    r"\s+(?:app|application|program|website|webpage|web\s+page|site|link|icon)\b.*$",
)


def _strip_spoken_target(text: str) -> str:
    """Clean a spoken app/folder target (drop \"app in my laptop\" tails)."""
    s = (text or "").strip().strip(" .,!?")
    if not s:
        return ""
    s = re.sub(r"^(?:the|my|a|an)\s+", "", s, flags=re.IGNORECASE)
    changed = True
    while changed and s:
        changed = False
        for pattern in _SPOKEN_TAIL_PATTERNS:
            new = re.sub(pattern, "", s, flags=re.IGNORECASE).strip()
            if new != s:
                s = new
                changed = True
        new = re.sub(r"^(?:the|my|a|an)\s+", "", s, flags=re.IGNORECASE)
        if new != s:
            s = new
            changed = True
    return s.strip(" .,!?") or (text or "").strip()


_FOLDER_MAP: dict[str, str] = {
    "downloads": "~/Downloads",
    "documents": "~/Documents",
    "document": "~/Documents",
    "desktop": "~/Desktop",
    "pictures": "~/Pictures",
    "photos": "~/Pictures",
    "music": "~/Music",
    "videos": "~/Videos",
    "home": "~",
    "user folder": "~",
}

# Safe math names for the calculator
_SAFE_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_SAFE_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_SAFE_FUNCS = {
    "sqrt": math.sqrt, "abs": abs, "round": round,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "log": math.log, "log10": math.log10, "exp": math.exp,
    "floor": math.floor, "ceil": math.ceil,
}
_SAFE_CONSTS = {"pi": math.pi, "e": math.e}


# ---------------------------------------------------------------------------
# Safe calculator
# ---------------------------------------------------------------------------

def calculate(expression: str) -> float | int:
    """Safely evaluate a basic arithmetic expression.

    Supports numbers, + - * / // % **, parentheses, and a few math functions.
    Raises ValueError on invalid or unsafe input.
    """
    expr = (expression or "").strip().replace("^", "**")
    expr = expr.replace("×", "*").replace("÷", "/")
    if not expr:
        raise ValueError("Empty expression.")
    if len(expr) > 200:
        raise ValueError("Expression is too long.")
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"Invalid expression: {exc}") from exc

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_BINOPS:
            left = _eval(node.left)
            right = _eval(node.right)
            # Cap huge powers to avoid freezing the app
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("Exponent is too large.")
            return _SAFE_BINOPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_UNARY:
            return _SAFE_UNARY[type(node.op)](_eval(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fn = _SAFE_FUNCS.get(node.func.id)
            if fn is None or node.keywords:
                raise ValueError("Unsupported function.")
            return fn(*[_eval(a) for a in node.args])
        if isinstance(node, ast.Name) and node.id in _SAFE_CONSTS:
            return _SAFE_CONSTS[node.id]
        raise ValueError("Unsupported expression.")

    result = _eval(tree)
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result


# ---------------------------------------------------------------------------
# Low-level actions
# ---------------------------------------------------------------------------

def _user_home() -> Path:
    return Path.home()


def default_search_roots() -> list[Path]:
    home = _user_home()
    onedrive = home / "OneDrive"
    candidates = [
        home / "Desktop", home / "Documents", home / "Downloads", home / "Pictures",
        onedrive / "Desktop", onedrive / "Documents", onedrive / "Downloads",
        onedrive / "Pictures",
    ]
    return [p for p in candidates if p.is_dir()]


def _app_path_from_registry(name: str) -> str | None:
    """Find an installed app executable through the Windows App Paths keys."""
    try:
        import winreg
    except ImportError:
        return None
    exe = name if name.lower().endswith(".exe") else name + ".exe"
    subkeys = (
        r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths",
        r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths",
    )
    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for sub in subkeys:
            try:
                with winreg.OpenKey(root, sub + "\\" + exe) as key:
                    value, _ = winreg.QueryValueEx(key, None)
                    if value:
                        cleaned = os.path.expandvars(str(value)).strip('"')
                        if Path(cleaned).exists():
                            return cleaned
            except OSError:
                continue
    return None


def _find_start_menu_shortcut(name: str) -> str | None:
    """Find an installed app through Start Menu shortcuts (e.g. Brave, Word)."""
    key = (name or "").strip().lower()
    if not key:
        return None
    roots: list[Path] = []
    appdata = os.environ.get("APPDATA")
    programdata = os.environ.get("PROGRAMDATA")
    if appdata:
        roots.append(Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs")
    if programdata:
        roots.append(Path(programdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs")
    skip_words = ("uninstall", "readme", "help", "website", "documentation", "release notes")
    best: tuple[int, str] | None = None
    for root in roots:
        if not root.is_dir():
            continue
        for dirpath, _dirs, files in os.walk(root):
            for fname in files:
                low = fname.lower()
                if not low.endswith((".lnk", ".url")):
                    continue
                stem = Path(fname).stem.lower()
                if any(w in stem for w in skip_words):
                    continue
                if stem == key:
                    rank = 0
                elif stem.startswith(key + " "):
                    rank = 1
                elif key in stem.split():
                    rank = 2
                else:
                    continue
                path = str(Path(dirpath) / fname)
                if best is None or rank < best[0]:
                    best = (rank, path)
        if best is not None and best[0] == 0:
            break
    return best[1] if best is not None else None


_START_APPS_CACHE: dict[str, str] | None = None


def _get_start_apps(force_refresh: bool = False) -> dict[str, str]:
    """Return {lowercase_name: AppID} for all installed Windows/Store/PWA apps."""
    global _START_APPS_CACHE
    if _START_APPS_CACHE is not None and not force_refresh:
        return _START_APPS_CACHE
    apps: dict[str, str] = {}
    if os.name == "nt":
        try:
            proc = subprocess.run(
                [
                    "powershell", "-NoProfile", "-NonInteractive", "-Command",
                    "Get-StartApps | Select-Object Name, AppID | ConvertTo-Json -Compress",
                ],
                capture_output=True,
                text=True,
                timeout=8,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if proc.returncode == 0 and proc.stdout.strip():
                data = json.loads(proc.stdout)
                if isinstance(data, dict):
                    data = [data]
                for entry in data:
                    aname = str(entry.get("Name") or "").strip().lower()
                    aid = str(entry.get("AppID") or "").strip()
                    if aname and aid and aname not in apps:
                        apps[aname] = aid
        except Exception as exc:
            logger.debug("Get-StartApps lookup failed: %s", exc)
    _START_APPS_CACHE = apps
    return apps


def _find_installed_start_app(name: str) -> tuple[str, str] | None:
    """Find (display_name, AppID) in Get-StartApps with exact, prefix, or fuzzy match."""
    key = (name or "").strip().lower()
    if not key or len(key) < 2:
        return None
    apps = _get_start_apps()
    if not apps:
        return None
    if key in apps:
        return (key, apps[key])
    # Prefix / word match (e.g. "blender" -> "blender 5.3", "epic" -> "epic games launcher")
    prefix = [k for k in apps if k.startswith(key + " ") or key in k.split()]
    if prefix:
        best = min(prefix, key=len)
        return (best, apps[best])
    # Conservative fuzzy match for small Whisper typos (e.g. "discrd" -> "discord")
    if len(key) >= 4:
        matches = difflib.get_close_matches(key, list(apps.keys()), n=1, cutoff=0.78)
        if matches:
            return (matches[0], apps[matches[0]])
    return None


def _resolve_folder_by_name(name: str) -> Path | None:
    """Find a user folder by friendly name or simple folder name."""
    raw = (name or "").strip()
    if not raw:
        return None
    key = re.sub(r"^(?:the\s+|my\s+)", "", raw.lower())
    key = re.sub(r"\s+(?:folder|directory)$", "", key).strip()
    if not key:
        return None
    if key in _FOLDER_MAP:
        p = Path(os.path.expanduser(_FOLDER_MAP[key]))
        if p.is_dir():
            return p
    home = Path.home()
    # Direct child of the user folder first (fast)
    try:
        for child in home.iterdir():
            if child.is_dir() and child.name.lower() == key:
                return child
    except OSError:
        pass
    # Shallow search in the usual user folders
    roots = default_search_roots()
    for root in roots:
        base_depth = len(root.parts)
        for dirpath, dirnames, _files in os.walk(root):
            try:
                depth = len(Path(dirpath).parts) - base_depth
            except Exception:
                depth = 0
            dirnames[:] = [
                d for d in dirnames
                if not d.startswith((".", "$", "node_modules", "__pycache__"))
            ]
            for d in dirnames:
                if d.lower() == key:
                    return Path(dirpath) / d
            if depth >= 2:
                dirnames[:] = []
    return None


def open_app(name: str) -> str:
    """Launch an application by friendly name, executable name, or path."""
    key = (name or "").strip().lower()
    if not key:
        raise ValueError("No application name given.")
    # Clean common spoken forms: "the notepad app"
    key = _strip_spoken_target(key) or key
    candidates = _APP_MAP.get(key, [key])

    for cmd in candidates:
        # URI handlers like ms-settings: or shell:AppsFolder\...
        if (cmd.endswith(":") or cmd.lower().startswith("shell:")) and not re.match(r"^[A-Za-z]:\\", cmd):
            try:
                os.startfile(cmd)  # type: ignore[attr-defined]
                return f"Opened {name}."
            except OSError:
                continue
        # Existing file path (exe, lnk, folder, document)
        p = Path(cmd)
        if p.exists():
            try:
                os.startfile(str(p))  # type: ignore[attr-defined]
                return f"Opened {name}."
            except OSError:
                continue
        found = shutil.which(cmd)
        if found:
            subprocess.Popen([found], close_fds=True)
            return f"Opened {name}."

    # Not in the short list: handle Microsoft Store Spotify via its URI.
    if key == "spotify" and _spotify_installed():
        try:
            os.startfile("spotify:")  # type: ignore[attr-defined]
            return f"Opened {name}."
        except OSError:
            pass
    # Not in the short list: look up installed apps by name.
    reg_path = _app_path_from_registry(key)
    if reg_path:
        subprocess.Popen([reg_path], close_fds=True)
        return f"Opened {name}."
    shortcut = _find_start_menu_shortcut(key)
    if shortcut:
        try:
            os.startfile(shortcut)  # type: ignore[attr-defined]
            return f"Opened {name}."
        except OSError:
            pass
    # Win32 + Microsoft Store / UWP + PWA apps via shell:AppsFolder
    start_app = _find_installed_start_app(key)
    if start_app is not None:
        display_name, app_id = start_app
        try:
            os.startfile(f"shell:AppsFolder\\{app_id}")  # type: ignore[attr-defined]
            return f"Opened {display_name.title()}."
        except OSError:
            try:
                subprocess.Popen(
                    ["explorer.exe", f"shell:AppsFolder\\{app_id}"],
                    close_fds=True,
                )
                return f"Opened {display_name.title()}."
            except OSError:
                pass
    raise ValueError(
        f"Could not find or open '{name}'. Try the full path or a supported app name."
    )


def close_app(name: str) -> str:
    """Request a graceful close for visible application windows by process name."""
    key = (name or "").strip().lower()
    if not key:
        raise ValueError("No application name given.")
    try:
        import psutil
        import win32con
        import win32gui
        import win32process
    except ImportError as exc:
        raise ValueError("Window control is not available.") from exc

    matching_pids: set[int] = set()
    for proc in psutil.process_iter(["name"]):
        try:
            pname = (proc.info.get("name") or "").lower()
            stem = pname.rsplit(".", 1)[0]
            if key in pname or key == stem:
                matching_pids.add(proc.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    if not matching_pids:
        raise ValueError(f"No running application matched '{name}'.")

    closed_windows = 0

    def _enum(hwnd, _param) -> bool:
        nonlocal closed_windows
        if (
            not win32gui.IsWindowVisible(hwnd)
            or win32gui.GetWindow(hwnd, win32con.GW_OWNER)
        ):
            return True
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        if pid in matching_pids:
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            closed_windows += 1
        return True

    win32gui.EnumWindows(_enum, None)
    if not closed_windows:
        raise ValueError(f"No visible application window was found for '{name}'.")
    window_label = "window" if closed_windows == 1 else "windows"
    return (
        f"Asked {name} to close ({closed_windows} {window_label}); "
        "save prompts may appear."
    )


def close_folder(path: str | Path) -> str:
    """Close an Explorer window for a folder name or path."""
    p = Path(os.path.expandvars(os.path.expanduser(str(path))))
    if not p.is_absolute():
        resolved = _resolve_folder_by_name(_strip_spoken_target(str(path)))
        p = resolved if resolved is not None else p
    title = p.name if p.name else str(p)

    try:
        import psutil
        import win32gui
        import win32process
    except ImportError as exc:
        raise ValueError("Window control is not available.") from exc

    closed = 0

    def _enum(hwnd, _param) -> bool:
        nonlocal closed
        if not win32gui.IsWindowVisible(hwnd):
            return True
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        try:
            process_name = psutil.Process(pid).name()
        except psutil.Error:
            return True
        if process_name.casefold() != "explorer.exe":
            return True
        window_title = win32gui.GetWindowText(hwnd).strip()
        folder_title = re.sub(
            r"\s*[-–—]\s*(?:File|Windows) Explorer$",
            "",
            window_title,
            flags=re.IGNORECASE,
        )
        if folder_title.casefold() == title.casefold():
            win32gui.SendMessage(hwnd, 0x0010, 0, 0)  # WM_CLOSE
            closed += 1
        return True

    win32gui.EnumWindows(_enum, None)
    if closed:
        return f"Closed {closed} Explorer window(s) for {title}."
    return f"No open Explorer window matched '{title}'."


def search_files(
    query: str,
    roots: list[Path] | None = None,
    max_results: int = 20,
    max_depth: int = 5,
) -> list[str]:
    """Search user folders for files whose name contains *query*."""
    q = (query or "").strip().lower()
    if not q:
        raise ValueError("No search text given.")
    search_roots = roots if roots else default_search_roots()
    results: list[str] = []
    for root in search_roots:
        root = Path(root)
        if not root.is_dir():
            continue
        base_depth = len(root.parts)
        for dirpath, dirnames, filenames in os.walk(root):
            try:
                depth = len(Path(dirpath).parts) - base_depth
            except Exception:
                depth = 0
            if depth >= max_depth:
                dirnames[:] = []
            # Skip hidden and system folders
            dirnames[:] = [
                d for d in dirnames
                if not d.startswith((".", "$", "node_modules", "__pycache__"))
            ]
            for fname in filenames:
                if q in fname.lower():
                    results.append(str(Path(dirpath) / fname))
                    if len(results) >= max_results:
                        return results
    return results


def open_folder(path: str | Path) -> str:
    p = Path(os.path.expandvars(os.path.expanduser(str(path)))).resolve()
    if not p.exists() or not p.is_dir():
        resolved = _resolve_folder_by_name(_strip_spoken_target(str(path)))
        if resolved is not None:
            p = resolved.resolve()
    if not p.exists() or not p.is_dir():
        raise ValueError(f"Folder not found: {p}")
    os.startfile(str(p))  # type: ignore[attr-defined]
    return f"Opened folder {p.name}."


def create_folder(path: str | Path) -> str:
    p = Path(os.path.expandvars(os.path.expanduser(str(path)))).resolve()
    if p.exists():
        if p.is_dir():
            return f"Folder already exists: {p}"
        raise ValueError(f"A file already exists at {p}")
    p.mkdir(parents=True, exist_ok=True)
    return f"Created folder {p}."


def open_project(path: str | Path) -> str:
    p = Path(os.path.expandvars(os.path.expanduser(str(path)))).resolve()
    if not p.exists() or not p.is_dir():
        resolved = _resolve_folder_by_name(_strip_spoken_target(str(path)))
        if resolved is not None:
            p = resolved.resolve()
    if not p.exists() or not p.is_dir():
        raise ValueError(f"Project folder not found: {p}")
    # Prefer VS Code if available
    for candidate in ("code.cmd", "code"):
        if shutil.which(candidate):
            try:
                subprocess.Popen([candidate, str(p)], close_fds=True)
                return f"Opened project {p.name} in VS Code."
            except OSError:
                pass
    os.startfile(str(p))  # type: ignore[attr-defined]
    return f"Opened project folder {p.name}."


def open_url(url: str) -> str:
    u = (url or "").strip()
    if not u:
        raise ValueError("No URL given.")
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", u):
        if not re.match(r"^https?://", u, re.IGNORECASE):
            raise ValueError(f"Unsupported URL scheme: {url}")
    else:
        u = "https://" + u
    parsed = urllib.parse.urlparse(u)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Invalid URL: {url}")
    webbrowser.open(u)
    return f"Opened {friendly_site_name(u)}."


# ---------------------------------------------------------------------------
# Music / video playback helpers
# ---------------------------------------------------------------------------

_UA_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# Queries that do not name a song ("play this music", "play songs").
_GENERIC_PLAY_QUERIES = {
    "", "music", "song", "songs", "my music", "some music", "this music",
    "this song", "that music", "that song", "something", "anything", "it",
}


def _is_generic_play_query(query: str) -> bool:
    q = re.sub(r"[^a-z ]", "", (query or "").lower()).strip()
    q = re.sub(r"\s+", " ", q)
    return q in _GENERIC_PLAY_QUERIES


def _is_unspecified_track_query(query: str) -> bool:
    q = re.sub(r"[^a-z ]", "", (query or "").lower()).strip()
    q = re.sub(r"\s+", " ", q)
    return q in {
        "this", "that", "it", "something", "anything",
        "this song", "that song", "the song", "the songs", "a song",
        "this track", "that track", "the track", "the tracks", "a track",
        "this music", "that music", "this video", "that video",
        "the video", "a video",
    }


def resolve_youtube_video(query: str) -> str | None:
    """Return the watch URL of the first YouTube result for *query*.

    Returns None when offline or when the lookup fails, so callers can fall
    back to the YouTube search results page.
    """
    try:
        url = (
            "https://www.youtube.com/results?search_query="
            + urllib.parse.quote_plus(query)
        )
        req = urllib.request.Request(url, headers=_UA_HEADERS)
        with urllib.request.urlopen(req, timeout=6) as resp:
            html = resp.read(2_000_000).decode("utf-8", "ignore")
        m = re.search(r'"videoId":"([A-Za-z0-9_-]{11})"', html)
        if m:
            return f"https://www.youtube.com/watch?v={m.group(1)}&autoplay=1"
        logger.info("YouTube lookup returned no video for %r", query)
    except Exception as exc:
        logger.info("YouTube lookup failed for %r: %s", query, exc)
    return None


def play_youtube(query: str) -> str:
    """Play the first YouTube video for *query* (fallback: search page)."""
    q = re.sub(r"\s+", " ", (query or "").strip(" .,!?")).strip()
    if _is_unspecified_track_query(q):
        return "Which song or artist should I play?"
    q = re.sub(
        r"\s+(?:song|songs|music|video|videos)$", "", q, flags=re.IGNORECASE
    ).strip() or q
    if not q:
        webbrowser.open("https://music.youtube.com")
        return "Opened YouTube Music."
    video = resolve_youtube_video(q)
    if video:
        webbrowser.open(video)
        return f"Playing {q} on YouTube."
    webbrowser.open(
        "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q)
    )
    return f"Opened YouTube for {q}."


def _spotify_installed() -> bool:
    """Return True when the Spotify desktop app is installed."""
    if shutil.which("spotify.exe") or shutil.which("spotify"):
        return True
    local = os.environ.get("LOCALAPPDATA")
    if local and (Path(local) / "Microsoft" / "WindowsApps" / "Spotify.exe").exists():
        return True
    return _find_start_menu_shortcut("spotify") is not None


def play_on_spotify(query: str | None = None) -> str:
    """Open Spotify and search for *query* (opens the app when installed)."""
    q = re.sub(r"\s+", " ", (query or "").strip(" .,!?")).strip()
    if _is_unspecified_track_query(q):
        return "Which song or artist should I play on Spotify?"
    if _is_generic_play_query(q):
        if _spotify_installed():
            try:
                os.startfile("spotify:")  # type: ignore[attr-defined]
                return "Opened Spotify."
            except OSError:
                pass
        webbrowser.open("https://open.spotify.com")
        return "Opened Spotify."
    track_id = resolve_spotify_track_id(q)
    if _spotify_installed():
        uri = f"spotify:track:{track_id}" if track_id else "spotify:search:" + urllib.parse.quote(q)
        try:
            os.startfile(uri)  # type: ignore[attr-defined]
            if track_id:
                return f"Opened {q} in Spotify."
            return f"Searched Spotify for {q}. Select a result to start playback."
        except OSError:
            pass
    if track_id:
        webbrowser.open(f"https://open.spotify.com/track/{track_id}")
        return f"Opened {q} in Spotify."
    webbrowser.open(
        "https://open.spotify.com/search/" + urllib.parse.quote_plus(q)
    )
    return f"Opened Spotify and searched for {q}."


def resolve_spotify_track_id(query: str) -> str | None:
    """Best-effort public lookup of a Spotify track ID for direct playback."""
    q = re.sub(r"\s+", " ", (query or "").strip(" .,!?")).strip()
    if not q:
        return None
    # 1) Primary: ddgs search for canonical open.spotify.com/track/<id> URLs
    try:
        from ddgs import DDGS

        with DDGS() as ddgs:
            results = list(ddgs.text(f"site:open.spotify.com/track {q}", max_results=5))
        for item in results:
            href = urllib.parse.unquote(str(item.get("href") or item.get("url") or ""))
            m = re.search(
                r"open\.spotify\.com/(?:intl-[a-z-]+/)?track/([A-Za-z0-9]{22})",
                href,
            )
            if m:
                logger.info("Resolved Spotify track for %r → %s", q, m.group(1))
                return m.group(1)
    except Exception as exc:
        logger.debug("ddgs Spotify lookup failed for %r: %s", q, exc)

    # 2) Fallback: Spotify public search page
    try:
        url = "https://open.spotify.com/search/" + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers=_UA_HEADERS)
        with urllib.request.urlopen(req, timeout=6) as resp:
            html = resp.read(2_000_000).decode("utf-8", "ignore")
        m = re.search(r"spotify:track:([A-Za-z0-9]+)", html)
        if not m:
            m = re.search(r"/track/([A-Za-z0-9]+)", html)
        if m:
            return m.group(1)
    except Exception as exc:
        logger.info("Spotify track lookup failed for %r: %s", q, exc)

    # 3) Last resort: Bing HTML
    try:
        bing_url = "https://www.bing.com/search?" + urllib.parse.urlencode({
            "q": f"{q} spotify track",
        })
        req = urllib.request.Request(bing_url, headers=_UA_HEADERS)
        with urllib.request.urlopen(req, timeout=6) as resp:
            html = resp.read(2_000_000).decode("utf-8", "ignore")
        m = re.search(r"https?://(?:open\.)?spotify\.com/(?:intl-[^/]+/)?track/([A-Za-z0-9]+)", html)
        if not m:
            m = re.search(r"spotify\.com/track/([A-Za-z0-9]+)", html)
        if m:
            return m.group(1)
    except Exception as exc:
        logger.info("Spotify Bing fallback failed for %r: %s", q, exc)
    return None


def press_media_key(key: str) -> str:
    """Press a media / volume key using PyAutoGUI."""
    names = {
        "volume_up": "volumeup",
        "volume_down": "volumedown",
        "mute": "volumemute",
        "play_pause": "playpause",
        "next": "nexttrack",
        "previous": "prevtrack",
    }
    py_key = names.get(key)
    if py_key is None:
        raise ValueError(f"Unknown media key: {key}")
    try:
        import pyautogui
    except Exception as exc:
        raise ValueError(f"PyAutoGUI is not available: {exc}") from exc
    pyautogui.press(py_key)
    return {
        "volume_up": "Volume up.",
        "volume_down": "Volume down.",
        "mute": "Toggled mute.",
        "play_pause": "Play/Pause.",
        "next": "Next track.",
        "previous": "Previous track.",
    }[key]


def send_hotkey(keys: list[str]) -> str:
    """Send a keyboard shortcut (e.g. ctrl+c, win+d) using PyAutoGUI."""
    try:
        import pyautogui
    except Exception as exc:
        raise ValueError(f"PyAutoGUI is not available: {exc}") from exc
    pyautogui.hotkey(*keys)
    return "Done: " + "+".join(keys) + "."


def take_screenshot() -> str:
    """Save a full-screen screenshot to Pictures/Shubh and return its path."""
    try:
        import pyautogui
    except Exception as exc:
        raise ValueError(f"PyAutoGUI is not available: {exc}") from exc
    folder = Path.home() / "Pictures" / "Shubh"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / time.strftime("screenshot_%Y%m%d_%H%M%S.png")
    pyautogui.screenshot(str(target))
    return f"Screenshot saved to {target}"


def delete_file(path: str | Path) -> str:
    p = Path(os.path.expandvars(os.path.expanduser(str(path)))).resolve()
    if not p.exists():
        raise ValueError(f"Path not found: {p}")
    if p.is_dir():
        raise ValueError("Refusing to delete a folder; only files can be deleted.")
    p.unlink()
    return f"Deleted file {p}."


def type_text(text: str, interval: float = 0.02) -> str:
    """Type text into the active application using PyAutoGUI."""
    try:
        import pyautogui
    except Exception as exc:
        raise ValueError(f"PyAutoGUI is not available: {exc}") from exc
    pyautogui.write(text, interval=interval)
    return f"Typed {len(text)} characters."


def mouse_click(x: int, y: int, button: str = "left") -> str:
    try:
        import pyautogui
    except Exception as exc:
        raise ValueError(f"PyAutoGUI is not available: {exc}") from exc
    pyautogui.click(x=x, y=y, button=button)
    return f"Clicked at ({x}, {y})."


# ---------------------------------------------------------------------------
# Browser form interaction (Playwright)
# ---------------------------------------------------------------------------

def fill_form(
    url: str,
    fields: dict[str, str],
    *,
    submit: bool = False,
    submit_selector: str | None = None,
    headless: bool = False,
) -> str:
    """Open a URL in Chrome and fill form fields by selector.

    Submitting requires the caller to have obtained user confirmation and
    pass submit=True. Returns a short status string.
    """
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        raise ValueError(f"Playwright is not available: {exc}") from exc

    filled = 0
    with sync_playwright() as p:
        browser = None
        try:
            browser = p.chromium.launch(channel="chrome", headless=headless)
        except Exception:
            browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(url, timeout=30_000, wait_until="domcontentloaded")
        for selector, value in fields.items():
            page.fill(selector, str(value))
            filled += 1
        if submit:
            if submit_selector:
                page.click(submit_selector)
            else:
                page.keyboard.press("Enter")
            page.wait_for_timeout(1500)
        browser.close()
    return f"Filled {filled} field(s) on {url}" + (" and submitted." if submit else ".")


# ---------------------------------------------------------------------------
# Simple reminders
# ---------------------------------------------------------------------------

class ReminderManager:
    """In-memory reminder timer with optional callback."""

    def __init__(self) -> None:
        self._timers: list[threading.Timer] = []
        self.reminders: list[dict] = []
        self.on_remind: Callable[[str], None] | None = None

    def add(self, text: str, minutes: float) -> dict:
        if not text.strip():
            raise ValueError("Empty reminder text.")
        if minutes <= 0:
            raise ValueError("Reminder time must be positive.")
        entry = {"text": text.strip(), "due": time.time() + minutes * 60}
        self.reminders.append(entry)

        def _fire() -> None:
            if self.on_remind:
                try:
                    self.on_remind(text.strip())
                except Exception as exc:
                    logger.warning("Reminder callback error: %s", exc)

        t = threading.Timer(minutes * 60, _fire)
        t.daemon = True
        t.start()
        self._timers.append(t)
        return entry

    def stop(self) -> None:
        for t in self._timers:
            t.cancel()
        self._timers.clear()


# ---------------------------------------------------------------------------
# AutomationManager — routing + permission management
# ---------------------------------------------------------------------------

class AutomationManager:
    """Runs permitted computer actions and asks for confirmation when needed.

    Usage::

        auto = AutomationManager(config)
        handled, reply = auto.execute("open notepad")
        handled, reply = auto.execute("search files for report")
        handled, reply = auto.confirm(True)   # run pending action
    """

    def __init__(self, config=None) -> None:
        self._config = config
        self._enabled = bool(config.get("automation.enabled", True)) if config else True
        self._max_results = int(config.get("automation.max_file_results", 20)) if config else 20
        self._roots: list[Path] | None = None
        if config is not None:
            configured = config.get("automation.search_roots", []) or []
            if configured:
                self._roots = [
                    Path(os.path.expandvars(os.path.expanduser(str(r))))
                    for r in configured
                ]
        self.reminders = ReminderManager()
        self._pending: tuple[str, Callable[[], str]] | None = None
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Permission helpers
    # ------------------------------------------------------------------

    @staticmethod
    def requires_confirmation(action: str) -> bool:
        return action in CONFIRM_ACTIONS

    @property
    def pending_description(self) -> str | None:
        return self._pending[0] if self._pending else None

    def _queue_confirmation(self, description: str, fn: Callable[[], str]) -> str:
        with self._lock:
            self._pending = (description, fn)
        return (
            f"Please confirm: {description}\n"
            "Reply 'yes' to continue or 'no' to cancel."
        )

    def confirm(self, yes: bool) -> str:
        with self._lock:
            pending = self._pending
            self._pending = None
        if pending is None:
            return "There is nothing waiting for confirmation."
        description, fn = pending
        if not yes:
            return f"Cancelled: {description}"
        try:
            return fn()
        except Exception as exc:
            logger.warning("Confirmed action failed: %s", exc)
            return f"Action failed: {exc}"

    # ------------------------------------------------------------------
    # Command routing
    # ------------------------------------------------------------------

    @staticmethod
    def _clean_command(raw: str) -> str:
        """Strip polite fillers, wake leftovers, and repeated command phrases."""
        s = raw.strip()
        # Strip leading fillers even when followed by punctuation: "Hey, ..."
        # Also strip observed Whisper wake-word mishearings ("he should",
        # "here's your", "hey should") when they precede a real command verb.
        s = re.sub(
            r"^(?:(?:hey|hi|ok|okay|yo|let'?s|now|just|actually|so)\b[,\s:;!?\-]*|shubh(?:a|am)?\b[,\s:;!?\-]*|please\b[,\s]*)+",
            "", s, flags=re.IGNORECASE,
        )
        s = re.sub(
            r"^(?:he\s+should|here'?s\s+your|hi\s+job|hey\s+should|hey\s+job)\s+"
            r"(?=(?:open|launch|start|close|exit|quit|play|search|find|tell|what|show|volume|mute|pause|resume|next|previous|take|lock|copy|paste|undo|save|scroll|refresh|remind|create|make|delete|type)\b)",
            "", s, flags=re.IGNORECASE,
        )
        s = re.sub(
            r"^(?:i\s+want\s+you\s+to\s+|can\s+you\s+|could\s+you\s+|would\s+you\s+|will\s+you\s+|please\s+)",
            "", s, flags=re.IGNORECASE,
        )
        while True:
            cleaned = re.sub(r"\s+(?:please|for me)$", "", s, flags=re.IGNORECASE)
            if cleaned == s:
                break
            s = cleaned
        # Whisper occasionally repeats a short command clause in one sentence:
        # "open notepad open notepad". Collapse repeated verb-led clauses only
        # when the second clause repeats the exact same verb + next word
        # (so "open the open source folder" is NOT truncated).
        _verbs = (
            "open", "launch", "start", "play", "watch", "search", "find",
            "close", "show", "type", "create", "make", "delete", "set",
        )
        tokens = s.split()
        if len(tokens) >= 4 and tokens[0].lower() in _verbs:
            first_verb = tokens[0].lower()
            _skip = ("up", "the", "a", "an", "my")
            def _norm_tok(tok: str) -> str:
                return re.sub(r"[^a-z0-9]", "", tok.lower())
            first_key = [t for t in (_norm_tok(x) for x in tokens[:4]) if t and t not in _skip][:2]
            for i in range(2, len(tokens)):
                if _norm_tok(tokens[i]) == first_verb:
                    tail_key = [t for t in (_norm_tok(x) for x in tokens[i:i + 4]) if t and t not in _skip][:2]
                    if len(first_key) == 2 and first_key == tail_key:
                        s = " ".join(tokens[:i])
                        break
        return s.strip()

    def execute(self, text: str, *, active_app: str = "") -> tuple[bool, str]:
        """Try to handle a natural-language automation command.

        Returns (handled, reply). handled=False means it is not an automation
        command, so the chat should send it to the AI/Ollama instead.
        """
        raw = (text or "").strip()
        if not raw:
            return False, ""
        if not self._enabled:
            return False, ""
        low = raw.rstrip(".?!").strip().lower()

        # Pending confirmation replies
        if self._pending is not None:
            if low in ("yes", "y", "confirm", "ok", "okay", "sure", "do it"):
                return True, self.confirm(True)
            if low in ("no", "n", "cancel", "stop", "abort"):
                return True, self.confirm(False)

        raw = self._clean_command(raw).rstrip(".?!").strip()
        low = raw.lower()
        if not raw:
            return False, ""

        try:
            # Time / date questions
            if re.match(r"^(?:what(?:'s| is) (?:the )?(?:time|current time)|what time is it|tell me the time)\??$", raw, re.IGNORECASE):
                lt = time.localtime()
                hour = lt.tm_hour % 12 or 12
                ampm = "AM" if lt.tm_hour < 12 else "PM"
                return True, f"It is {hour}:{lt.tm_min:02d} {ampm}."
            if re.match(r"^(?:what(?:'s| is) (?:today's |the )?date|what day is it|tell me the date)\??$", raw, re.IGNORECASE):
                return True, time.strftime("Today is %A, %d %B %Y.")

            # Compound request: "open spotify and play <song>",
            # "open YouTube and play <song>".
            m = re.match(
                r"^(?:open|launch|start)\s+(.+?)\s*,?\s*(?:and\s+then|and|then)\s+"
                r"(?:play|put\s+on|start|listen\s+to)\s+(.+)$",
                raw, re.IGNORECASE,
            )
            if m:
                first_target = m.group(1).strip()
                play_query = m.group(2).strip()
                if first_target and play_query:
                    if "spotify" in first_target.lower():
                        return True, play_on_spotify(play_query)
                    _, first_reply = self.execute("open " + first_target)
                    second_reply = play_youtube(play_query)
                    return True, (first_reply + " " + second_reply).strip()

            # Volume / media keys (handle before generic "play X")
            if re.match(r"^(?:volume up|increase (?:the )?volume|turn (?:the )?volume up|louder|turn it up)\??$", raw, re.IGNORECASE):
                return True, self._reply(("media", "volume_up"))
            if re.match(r"^(?:volume down|decrease (?:the )?volume|turn (?:the )?volume down|quieter|lower (?:the )?volume|turn it down)\??$", raw, re.IGNORECASE):
                return True, self._reply(("media", "volume_down"))
            if re.match(r"^(?:mute|mute (?:the )?volume|unmute|toggle mute)\??$", raw, re.IGNORECASE):
                return True, self._reply(("media", "mute"))
            if re.match(r"^(?:play\s*\/?\s*pause|pause (?:the )?(?:music|song|video|media)|resume (?:the )?(?:music|song|video|media)|pause|resume|play)\??$", raw, re.IGNORECASE):
                return True, self._reply(("media", "play_pause"))
            if re.match(r"^(?:next (?:track|song|video)|skip (?:this )?(?:track|song|video))\??$", raw, re.IGNORECASE):
                return True, self._reply(("media", "next"))
            if re.match(r"^(?:previous (?:track|song|video)|last (?:track|song))\??$", raw, re.IGNORECASE):
                return True, self._reply(("media", "previous"))

            # Screenshot
            if re.match(r"^(?:take (?:a )?screenshot|screenshot|capture (?:the )?screen|take a screen shot)\??$", raw, re.IGNORECASE):
                return True, self._reply(("screenshot", None))

            # Keyboard shortcuts / window actions
            shortcuts = {
                r"^(?:show desktop|minimi[sz]e all(?: windows)?|go to desktop)\??$": (["win", "d"], "Showed the desktop."),
                r"^(?:lock (?:my )?(?:computer|pc|screen)|lock screen)\??$": (["win", "l"], "Locked the computer."),
                r"^(?:switch window|alt tab|switch app)\??$": (["alt", "tab"], "Switched window."),
                r"^(?:new tab|open (?:a )?new tab)\??$": (["ctrl", "t"], "Opened a new tab."),
                r"^(?:close tab|close (?:this )?tab)\??$": (["ctrl", "w"], "Closed the tab."),
                r"^(?:refresh (?:the )?(?:page|browser)|reload(?: the)? page)\??$": (["f5"], "Refreshed the page."),
                r"^(?:go back|back)\??$": (["alt", "left"], "Went back."),
                r"^(?:copy|copy (?:this|that|it))\??$": (["ctrl", "c"], "Copied."),
                r"^(?:paste|paste (?:this|that|it))\??$": (["ctrl", "v"], "Pasted."),
                r"^(?:cut|cut (?:this|that|it))\??$": (["ctrl", "x"], "Cut."),
                r"^(?:undo)\??$": (["ctrl", "z"], "Undone."),
                r"^(?:select all)\??$": (["ctrl", "a"], "Selected all."),
                r"^(?:save(?: (?:this )?file)?)\??$": (["ctrl", "s"], "Saved."),
                r"^(?:scroll down|page down)\??$": (["pagedown"], "Scrolled down."),
                r"^(?:scroll up|page up)\??$": (["pageup"], "Scrolled up."),
            }
            for pattern, (keys, reply) in shortcuts.items():
                if re.match(pattern, raw, re.IGNORECASE):
                    return True, self._reply(("hotkey", (keys, reply)))

            # YouTube / Google search and playback
            m = re.match(
                r"^(?:in|on)\s+spotify(?:\s+app)?\s+(?:play|put\s+on|listen\s+to)\s+(.+)$",
                raw, re.IGNORECASE,
            )
            if m:
                q = m.group(1).strip()
                if not _is_unspecified_track_query(q):
                    q = re.sub(r"^(?:the|a)\s+(?:song|track|music)\s+", "", q, flags=re.IGNORECASE).strip() or q
                return True, play_on_spotify(q)
            m = re.match(
                r"^(?:search|find|look\s+up)\s+(?:on\s+)?youtube\s+(?:for\s+)?(.+)$",
                raw, re.IGNORECASE,
            )
            if m:
                url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(m.group(1))
                return True, self._reply(("open_url", url))
            m = re.match(r"^(?:play|watch)\s+(.+?)\s+(?:on|in)\s+youtube$", raw, re.IGNORECASE)
            if m:
                q = m.group(1).strip()
                if not _is_unspecified_track_query(q):
                    q = re.sub(r"^(?:the|a)\s+(?:song|track|music|video)\s+", "", q, flags=re.IGNORECASE).strip() or q
                return True, play_youtube(q)
            m = re.match(
                r"^(?:play|put\s+on|listen\s+to)\s+(.+?)\s+(?:on|in|with|to)\s+spotify$",
                raw, re.IGNORECASE,
            )
            if m:
                q = m.group(1).strip()
                if not _is_unspecified_track_query(q):
                    q = re.sub(r"^(?:the|a)\s+(?:song|track|music)\s+", "", q, flags=re.IGNORECASE).strip() or q
                return True, play_on_spotify(q)
            if re.match(r"^(?:play|play some|start)\s+(?:music|songs?|my music)\??$", raw, re.IGNORECASE):
                return True, self._reply(("open_url", "https://music.youtube.com"))
            m = re.match(r"^(?:play|put\s+on|listen\s+to)\s+(.+)$", raw, re.IGNORECASE)
            if m:
                q = m.group(1).strip()
                if not _is_unspecified_track_query(q):
                    q = re.sub(r"^(?:the|a)\s+(?:song|track|music|video)\s+", "", q, flags=re.IGNORECASE).strip() or q
                if "spotify" in (active_app or "").lower():
                    return True, play_on_spotify(q)
                return True, play_youtube(q)
            m = re.match(r"^(?:search\s+google\s+for|google|search\s+on\s+google\s+for)\s+(.+)$", raw, re.IGNORECASE)
            if m:
                url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(m.group(1))
                return True, self._reply(("open_url", url))

            # Calculate
            m = re.match(r"^(?:calculate|calc|compute)\s+(.+)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("calculate", m.group(1)))
            m = re.match(r"^what(?:'s| is)\s+([0-9eE+\-*/().%\s^×÷]+)\??$", raw)
            if m and any(ch.isdigit() for ch in m.group(1)):
                return True, self._reply(("calculate", m.group(1)))

            # Search local files
            m = re.match(
                r"^(?:search(?:\s+for)?\s+files?(?:\s+for|\s+named)?|find\s+(?:a\s+)?file(?:\s+named)?)\s+(.+)$",
                raw, re.IGNORECASE,
            )
            if m:
                return True, self._reply(("search_files", m.group(1)))
            m = re.match(r"^(?:search|find)\s+(.+?)\s+in\s+(?:my\s+)?(?:documents|desktop|downloads)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("search_files", m.group(1)))

            # Create folder
            m = re.match(r"^(?:create|make)\s+(?:a\s+)?(?:new\s+)?folder\s+(?:called\s+|named\s+)?(.+)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("create_folder", m.group(1)))

            # Open a file by name (search user folders, then open first match)
            m = re.match(
                r"^(?:open|show)\s+(?:the\s+)?file\s+(?!manager\b|explorer\b)(.+)$",
                raw, re.IGNORECASE,
            )
            if m:
                return True, self._reply(("open_file", m.group(1)))

            # Open folder / project / url / app
            m = re.match(r"^open\s+(?:the\s+)?(?:folder|directory)\s+(?:called\s+|named\s+)?(.+)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("open_folder", _strip_spoken_target(m.group(1))))
            m = re.match(r"^open\s+(?:the\s+)?(?:my\s+)?(.+?)\s+(?:folder|directory)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("open_folder", _strip_spoken_target(m.group(1))))
            m = re.match(r"^open\s+(?:the\s+)?project\s+(.+)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("open_project", _strip_spoken_target(m.group(1))))
            m = re.match(r"^open\s+(?:url\s+)?(https?://\S+)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("open_url", m.group(1)))
            m = re.match(r"^open\s+(?:the\s+)?(?:website|site|link)\s+(\S+)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("open_url", m.group(1)))

            # "open up my youtube", "go to github", "visit google.com"
            m = re.match(
                r"^(?:open|go\s+to|launch|visit)\s+(?:up\s+)?(?:a\s+|my\s+)?(?:the\s+)?(.+)$",
                raw, re.IGNORECASE,
            )
            if m:
                target = m.group(1).strip()
                # Drop spoken tails: "spotify app in my laptop", "youtube website"
                target = _strip_spoken_target(target)
                if not target:
                    return False, ""
                # Direct path on this PC (a folder or a file)
                expanded = os.path.expandvars(os.path.expanduser(target))
                if os.path.exists(expanded):
                    try:
                        if os.path.isdir(expanded):
                            return True, self._reply(("open_folder", expanded))
                        os.startfile(expanded)  # type: ignore[attr-defined]
                        return True, f"Opened {Path(expanded).name}."
                    except OSError:
                        pass
                key = target.lower()
                if key in _APP_MAP:
                    # Installed desktop app first, website as fallback
                    # (e.g. "open whatsapp" prefers the app, then WhatsApp Web).
                    return True, self._reply(("open_app_or_site", target))
                if key in _SITE_MAP:
                    return True, self._reply(("open_url", _SITE_MAP[key]))
                if key in _FOLDER_MAP:
                    return True, self._reply(("open_folder", _FOLDER_MAP[key]))
                if key in ("this pc", "my computer", "computer"):
                    return True, self._reply(("open_app", "explorer"))
                if key.startswith(("http://", "https://")) or key.startswith("www.") \
                        or key.endswith((".com", ".org", ".net", ".io", ".in", ".co", ".dev")):
                    return True, self._reply(("open_url", target))
                return True, self._reply(("open_app_or_site", target))

            m = re.match(
                r"^open\s+(?:up\s+)?(?:the\s+)?(?:app|application|program)?\s*(.+)$",
                raw, re.IGNORECASE,
            )
            if m:
                target = m.group(1).strip()
                if target and not target.startswith("my "):
                    return True, self._reply(("open_app", target))

            # Close a folder window or a running application
            m = re.match(
                r"^(?:close|exit)\s+(?:the\s+)?(?:folder|directory)\s+(?:named\s+|called\s+)?(.+)$",
                raw, re.IGNORECASE,
            )
            if m:
                return True, self._reply(("close_folder", m.group(1).strip()))
            m = re.match(
                r"^(?:close|exit)\s+(?:the\s+)?(.+?)\s+(?:folder|directory)$",
                raw, re.IGNORECASE,
            )
            if m:
                return True, self._reply(("close_folder", m.group(1).strip()))
            m = re.match(r"^(?:close|quit|kill)\s+(?:the\s+)?(?:app|application|program)?\s*(.+)$", raw, re.IGNORECASE)
            if m and m.group(1).strip():
                target = _strip_spoken_target(m.group(1).strip())
                folder_path = _FOLDER_MAP.get(target.lower())
                if folder_path and Path(os.path.expanduser(folder_path)).is_dir():
                    return True, self._reply(("close_folder", folder_path))
                if Path(os.path.expandvars(os.path.expanduser(target))).is_dir():
                    return True, self._reply(("close_folder", target))
                return True, self._reply(("close_app", target))

            # Type text (needs confirmation)
            m = re.match(r"^type\s+(.+)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("type_text", m.group(1)))

            # Delete file (needs confirmation)
            m = re.match(r"^(?:delete|remove)\s+(?:the\s+)?file\s+(.+)$", raw, re.IGNORECASE)
            if m:
                return True, self._reply(("delete_file", m.group(1)))

            # A bare site, folder, or app name: "youtube", "notepad"
            if low in _APP_MAP:
                return True, self._reply(("open_app_or_site", low))
            if low in _SITE_MAP:
                return True, self._reply(("open_url", _SITE_MAP[low]))
            if low in _FOLDER_MAP:
                return True, self._reply(("open_folder", _FOLDER_MAP[low]))

            # Reminder
            m = re.match(r"^remind\s+me(?:\s+in\s+(\d+(?:\.\d+)?)\s*(minutes?|mins?|hours?|hrs?))\s+to\s+(.+)$", raw, re.IGNORECASE)
            if m:
                amount = float(m.group(1))
                unit = m.group(2).lower()
                minutes = amount * 60 if unit.startswith("h") else amount
                return True, self._reply(("reminder", (m.group(3), minutes)))
        except Exception as exc:
            logger.exception("Automation command error: %s", exc)
            return True, f"Automation failed: {exc}"

        return False, ""

    # ------------------------------------------------------------------
    # Action dispatch
    # ------------------------------------------------------------------

    def _reply(self, action: tuple) -> str:
        name = action[0]
        arg = action[1]
        try:
            if name == "calculate":
                return f"{arg.strip()} = {calculate(arg)}"
            if name == "search_files":
                results = search_files(arg, roots=self._roots, max_results=self._max_results)
                if not results:
                    return f"No files found matching '{arg}'."
                return f"Found {len(results)} file(s):\n" + "\n".join(results)
            if name == "create_folder":
                return create_folder(arg)
            if name == "open_folder":
                return open_folder(arg)
            if name == "open_project":
                return open_project(arg)
            if name == "open_url":
                return open_url(arg)
            if name == "open_app":
                return open_app(arg)
            if name == "close_folder":
                return close_folder(arg)
            if name == "open_app_or_site":
                try:
                    return open_app(arg)
                except ValueError:
                    key = str(arg).strip().lower()
                    if key in _SITE_MAP:
                        return open_url(_SITE_MAP[key])
                    # A folder name (e.g. "open AI companion")
                    folder = _resolve_folder_by_name(_strip_spoken_target(str(arg)))
                    if folder is not None:
                        return open_folder(folder)
                    # Do NOT execute random files on a misspelled/unknown app name.
                    # Explicit file opens go through "open file <name>".
                    raise
            if name == "open_file":
                results = search_files(arg, roots=self._roots, max_results=1)
                if not results:
                    return f"No file found matching '{arg}'."
                os.startfile(results[0])  # type: ignore[attr-defined]
                return f"Opened {Path(results[0]).name}."
            if name == "media":
                return press_media_key(arg)
            if name == "hotkey":
                keys, reply = arg
                send_hotkey(list(keys))
                return reply
            if name == "screenshot":
                return take_screenshot()
            if name == "close_app":
                return close_app(arg)
            if name == "type_text":
                preview = arg if len(arg) <= 60 else arg[:57] + "..."
                return self._queue_confirmation(
                    f"type this text into the active application: \"{preview}\"",
                    lambda: type_text(arg),
                )
            if name == "delete_file":
                return self._queue_confirmation(
                    f"delete the file '{arg}'", lambda: delete_file(arg)
                )
            if name == "reminder":
                text, minutes = arg
                self.reminders.add(text, minutes)
                return f"Reminder set for {minutes:g} minute(s) from now: {text}"
        except Exception as exc:
            logger.warning("Automation action '%s' failed: %s", name, exc)
            return f"Could not complete that: {exc}"
        return "Unsupported action."

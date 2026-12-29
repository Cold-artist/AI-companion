"""Configuration management with default overlay and safe persistence."""

from __future__ import annotations

import copy
import json
import logging
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "default_config.json"
USER_CONFIG_PATH = PROJECT_ROOT / "data" / "config.json"

logger = logging.getLogger("companion.config")


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Return a new dict merging override values recursively into base."""
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


class ConfigManager:
    """Loads defaults, overlays user overrides, and saves atomically."""

    def __init__(
        self,
        default_path: Path = DEFAULT_CONFIG_PATH,
        user_path: Path = USER_CONFIG_PATH,
    ) -> None:
        self.default_path = Path(default_path)
        self.user_path = Path(user_path)
        self.data: dict[str, Any] = {}
        self.warnings: list[str] = []
        self.load()

    def load(self) -> dict[str, Any]:
        """Load default configuration and merge user overrides if valid."""
        self.warnings.clear()
        defaults = self._read_json(self.default_path, label="default config")
        if not isinstance(defaults, dict):
            self.warnings.append(
                f"Default config missing or invalid at {self.default_path}; using empty defaults."
            )
            defaults = {}

        if self.user_path.exists():
            user_data = self._read_json(self.user_path, label="user config")
            if isinstance(user_data, dict):
                self.data = _deep_merge(defaults, user_data)
            else:
                msg = (
                    f"User config at {self.user_path} is corrupted or invalid; "
                    "falling back to defaults."
                )
                self.warnings.append(msg)
                logger.warning(msg)
                self.data = copy.deepcopy(defaults)
        else:
            self.data = copy.deepcopy(defaults)

        return self.data

    def _read_json(self, path: Path, *, label: str) -> Any:
        try:
            with path.open("r", encoding="utf-8") as fh:
                return json.load(fh)
        except FileNotFoundError:
            logger.warning("Missing %s file: %s", label, path)
            return None
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Failed to read %s file (%s): %s", label, path, exc)
            return None

    def get(self, dotted_key: str, default: Any = None) -> Any:
        """Fetch a nested config value using dot notation (e.g., 'app.version')."""
        node: Any = self.data
        for part in dotted_key.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    def set(self, dotted_key: str, value: Any) -> None:
        """Set a nested config value using dot notation, creating dicts as needed."""
        parts = dotted_key.split(".")
        node = self.data
        for part in parts[:-1]:
            existing = node.get(part)
            if not isinstance(existing, dict):
                existing = {}
                node[part] = existing
            node = existing
        node[parts[-1]] = value

    def save(self) -> Path:
        """Atomically persist the current configuration to user_path."""
        self.user_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.user_path.with_suffix(".json.tmp")
        with temp_path.open("w", encoding="utf-8") as fh:
            json.dump(self.data, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        temp_path.replace(self.user_path)
        return self.user_path

    def resolve_path(self, relative_or_absolute: str | Path) -> Path:
        """Resolve a config path relative to PROJECT_ROOT if not absolute."""
        path = Path(relative_or_absolute)
        if path.is_absolute():
            return path
        return PROJECT_ROOT / path

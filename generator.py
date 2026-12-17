"""Website and session generator for I Was Watching On You (HAS WATCHING)."""

from __future__ import annotations

import json
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SESSIONS_FILE = DATA_DIR / "sessions.json"
CONFIG_FILE = DATA_DIR / "config.json"


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not SESSIONS_FILE.exists():
        SESSIONS_FILE.write_text("{}", encoding="utf-8")


def load_config() -> Dict[str, Any]:
    """Load configuration from data/config.json."""
    _ensure_data_dir()
    if not CONFIG_FILE.exists():
        return {
            "project_name": "I Was Watching On You",
            "banner": "HAS WATCHING",
            "version": "1.0.0",
            "developer": "Sam Nahutdo",
            "tagline": "Every Coordinate Tells a Story.",
            "host": "127.0.0.1",
            "port": 8080,
            "use_https": False,
            "ssl_cert": "",
            "ssl_key": "",
            "default_session_ttl_minutes": 30,
            "site_title": "Authorized Location Sharing Demonstration",
            "site_theme": "dark",
        }
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))


def save_config(config: Dict[str, Any]) -> None:
    """Persist configuration to data/config.json."""
    _ensure_data_dir()
    CONFIG_FILE.write_text(json.dumps(config, indent=2), encoding="utf-8")


def load_sessions() -> Dict[str, Dict[str, Any]]:
    """Load all demonstration sessions from data/sessions.json."""
    _ensure_data_dir()
    try:
        data = json.loads(SESSIONS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_sessions(sessions: Dict[str, Dict[str, Any]]) -> None:
    """Save demonstration sessions to data/sessions.json."""
    _ensure_data_dir()
    SESSIONS_FILE.write_text(json.dumps(sessions, indent=2), encoding="utf-8")


def create_session(
    title: str = "Authorized Location Sharing Demonstration",
    theme: str = "dark",
    ttl_minutes: int = 30,
    operator_name: str = "Sam Nahutdo",
) -> Dict[str, Any]:
    """Create a new expiring educational demonstration session."""
    normalized_theme = theme.strip().lower()
    if normalized_theme not in {"dark", "light"}:
        normalized_theme = "dark"

    ttl = max(1, min(int(ttl_minutes), 1440))
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=ttl)
    session_id = f"HWS-{secrets.token_hex(4).upper()}"

    session_data: Dict[str, Any] = {
        "session_id": session_id,
        "share_token": secrets.token_urlsafe(32),
        "title": title.strip() or "Authorized Location Sharing Demonstration",
        "theme": normalized_theme,
        "operator": operator_name.strip() or "Sam Nahutdo",
        "created_at": now.isoformat(),
        "expires_at": expires_at.isoformat(),
        "ttl_minutes": ttl,
        "active": True,
        "submissions_count": 0,
    }

    sessions = load_sessions()
    sessions[session_id] = session_data
    save_sessions(sessions)

    config = load_config()
    config["site_title"] = session_data["title"]
    config["site_theme"] = normalized_theme
    save_config(config)

    return session_data


def is_session_valid(session: Dict[str, Any] | None) -> bool:
    """Return True if the session exists, is active, and has not expired."""
    if not session or not session.get("active", False):
        return False
    expires_raw = session.get("expires_at")
    if not expires_raw:
        return False
    try:
        expires_at = datetime.fromisoformat(expires_raw)
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        return datetime.now(timezone.utc) < expires_at
    except ValueError:
        return False

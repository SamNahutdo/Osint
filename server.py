"""Flask server and JSON storage for I Was Watching On You (HAS WATCHING)."""

from __future__ import annotations

import json
import logging
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from flask import Flask, abort, jsonify, render_template, request

from generator import (
    DATA_DIR,
    is_session_valid,
    load_config,
    load_sessions,
    save_sessions,
)

BASE_DIR = Path(__file__).resolve().parent
LOCATIONS_FILE = DATA_DIR / "locations.json"

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

_STORAGE_LOCK = threading.Lock()


def build_map_urls(latitude: float, longitude: float) -> Tuple[str, str]:
    """Generate Google Maps and Apple Maps URLs for coordinates."""
    google_url = f"https://www.google.com/maps?q={latitude:.6f},{longitude:.6f}"
    apple_url = f"https://maps.apple.com/?ll={latitude:.6f},{longitude:.6f}&q=Shared+Location"
    return google_url, apple_url


def load_locations() -> List[Dict[str, Any]]:
    """Load saved location records from data/locations.json."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not LOCATIONS_FILE.exists():
        LOCATIONS_FILE.write_text("[]", encoding="utf-8")
        return []
    try:
        data = json.loads(LOCATIONS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_locations(records: List[Dict[str, Any]]) -> None:
    """Persist location records to data/locations.json."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LOCATIONS_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")


def clear_locations() -> None:
    """Clear all saved location records."""
    with _STORAGE_LOCK:
        save_locations([])


def validate_submission_payload(payload: Any) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Validate incoming authorized location submission payload."""
    if not isinstance(payload, dict):
        return False, "Invalid JSON payload.", None

    if payload.get("consent") is not True:
        return False, "Explicit participant consent is required.", None

    session_id = str(payload.get("session_id", "")).strip()
    if not session_id:
        return False, "Session ID is required.", None

    try:
        lat = float(payload["latitude"])
        lon = float(payload["longitude"])
        acc = float(payload.get("accuracy", 0.0))
    except (KeyError, TypeError, ValueError):
        return False, "Valid numeric latitude, longitude, and accuracy are required.", None

    if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
        return False, "Coordinates out of valid range.", None

    if acc < 0:
        return False, "Accuracy must be non-negative.", None

    return True, "", {
        "session_id": session_id,
        "latitude": round(lat, 6),
        "longitude": round(lon, 6),
        "accuracy": round(acc, 2),
        "consent": True,
        "simulated": bool(payload.get("simulated", False)),
    }


def record_location(validated: Dict[str, Any]) -> Dict[str, Any]:
    """Store a validated location submission and update session count."""
    google_url, apple_url = build_map_urls(validated["latitude"], validated["longitude"])
    now_iso = datetime.now(timezone.utc).isoformat()

    record: Dict[str, Any] = {
        "session_id": validated["session_id"],
        "latitude": validated["latitude"],
        "longitude": validated["longitude"],
        "accuracy": validated["accuracy"],
        "timestamp": now_iso,
        "consent_status": "GRANTED",
        "simulated": validated["simulated"],
        "google_maps_url": google_url,
        "apple_maps_url": apple_url,
    }

    with _STORAGE_LOCK:
        records = load_locations()
        records.append(record)
        save_locations(records)

        sessions = load_sessions()
        if validated["session_id"] in sessions:
            sessions[validated["session_id"]]["submissions_count"] = (
                int(sessions[validated["session_id"]].get("submissions_count", 0)) + 1
            )
            save_sessions(sessions)

    return record


@app.route("/data/<path:_subpath>")
def block_data_access(_subpath: str):
    """Prevent any public HTTP access to local JSON storage."""
    abort(403)


@app.route("/")
def index():
    """Render the active demonstration page or a notice if no active session exists."""
    sessions = load_sessions()
    requested_id = request.args.get("session", "").strip()

    session = sessions.get(requested_id) if requested_id else None
    if session is None:
        # Pick the most recent valid session if no query param was provided
        valid_sessions = [s for s in sessions.values() if is_session_valid(s)]
        if valid_sessions:
            valid_sessions.sort(key=lambda s: s.get("created_at", ""), reverse=True)
            session = valid_sessions[0]

    if not is_session_valid(session):
        return (
            "<h1>Session Unavailable</h1>"
            "<p>No active or unexpired demonstration session was found. "
            "Generate a new session from the HAS WATCHING terminal menu.</p>",
            404,
        )

    app.logger.info("VISIT session=%s", session["session_id"])
    return render_template(
        "index.html",
        title=session["title"],
        theme=session["theme"],
        operator=session["operator"],
        session_id=session["session_id"],
        expires_at=session["expires_at"],
    )


@app.route("/api/submit", methods=["POST"])
def api_submit():
    """Accept a one-time, consent-verified location submission."""
    payload = request.get_json(silent=True)
    ok, error_msg, validated = validate_submission_payload(payload)
    if not ok or validated is None:
        return jsonify({"error": error_msg}), 400

    sessions = load_sessions()
    session = sessions.get(validated["session_id"])
    if not is_session_valid(session):
        return jsonify({"error": "Session is invalid or has expired."}), 403

    record = record_location(validated)
    app.logger.info(
        "CONSENTED_LOCATION session=%s latitude=%s longitude=%s accuracy=%sm",
        record["session_id"],
        record["latitude"],
        record["longitude"],
        record["accuracy"],
    )
    return jsonify({"status": "recorded", "record": record}), 201


def run_server(
    host: Optional[str] = None,
    port: Optional[int] = None,
    use_https: Optional[bool] = None,
    ssl_cert: Optional[str] = None,
    ssl_key: Optional[str] = None,
) -> None:
    """Start the Flask server using config.json defaults or overrides."""
    config = load_config()
    bind_host = host or config.get("host", "127.0.0.1")
    bind_port = int(port or config.get("port", 8080))
    https_enabled = config.get("use_https", False) if use_https is None else use_https

    ssl_context = None
    if https_enabled:
        cert = ssl_cert or config.get("ssl_cert", "")
        key = ssl_key or config.get("ssl_key", "")
        if cert and key and Path(cert).exists() and Path(key).exists():
            ssl_context = (cert, key)
        else:
            ssl_context = "adhoc"

    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    app.run(host=bind_host, port=bind_port, debug=False, use_reloader=False, ssl_context=ssl_context)


if __name__ == "__main__":
    run_server()

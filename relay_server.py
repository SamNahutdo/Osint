"""Token-protected API for consented submissions relayed from Vercel."""

from __future__ import annotations

import hmac
import os
from typing import Any

from flask import Flask, jsonify, request

import server
from generator import is_session_valid, load_sessions

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


@app.post("/api/submit")
def api_submit():
    """Accept an explicitly confirmed location from the authenticated Vercel relay."""
    api_token = os.environ.get("HAS_WATCHING_API_TOKEN", "")
    if not api_token:
        return jsonify({"error": "Kali relay is not configured."}), 503

    authorization = request.headers.get("Authorization", "")
    scheme, separator, supplied_token = authorization.partition(" ")
    if (
        not separator
        or scheme.lower() != "bearer"
        or not hmac.compare_digest(supplied_token, api_token)
    ):
        return jsonify({"error": "Unauthorized relay request."}), 401

    payload: Any = request.get_json(silent=True)
    if not isinstance(payload, dict) or payload.get("share_confirmed") is not True:
        return jsonify({"error": "Explicit sharing confirmation is required."}), 400

    ok, error_message, validated = server.validate_submission_payload(payload)
    if not ok or validated is None:
        return jsonify({"error": error_message}), 400

    session = load_sessions().get(validated["session_id"])
    if not is_session_valid(session):
        return jsonify({"error": "Session is invalid or has expired."}), 403
    expected_share_token = str(session.get("share_token", ""))
    supplied_share_token = str(payload.get("share_token", ""))
    if not expected_share_token or not supplied_share_token:
        return jsonify({"error": "Session sharing link is invalid."}), 403
    if not hmac.compare_digest(
        supplied_share_token,
        expected_share_token,
    ):
        return jsonify({"error": "Session sharing link is invalid."}), 403

    record = server.record_location(validated)
    app.logger.info(
        "CONSENTED_LOCATION session=%s latitude=%s longitude=%s accuracy=%sm",
        record["session_id"],
        record["latitude"],
        record["longitude"],
        record["accuracy"],
    )
    return jsonify({"status": "recorded", "session_id": record["session_id"]}), 201


def run_server() -> None:
    """Run the relay API on loopback; expose only this port through a protected tunnel."""
    if not os.environ.get("HAS_WATCHING_API_TOKEN"):
        raise RuntimeError("Set HAS_WATCHING_API_TOKEN before starting the relay API.")
    app.run(host="127.0.0.1", port=8081, debug=False, use_reloader=False)


if __name__ == "__main__":
    run_server()

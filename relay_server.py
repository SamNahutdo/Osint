"""Public demo website and consented location API for the Kali Quick Tunnel."""

from __future__ import annotations

import hmac
import os
from pathlib import Path
from typing import Any

from flask import Flask, abort, jsonify, request, send_from_directory

import server
from generator import is_session_valid, load_sessions

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend-website"


@app.get("/")
def index():
    """Serve the consent-based location demo."""
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/health")
def health():
    """Report readiness to the one-command launcher."""
    return jsonify({"status": "ok"})


@app.get("/<path:asset_name>")
def frontend_asset(asset_name: str):
    """Serve only the public page's required static assets."""
    if asset_name not in {"app.js", "styles.css"}:
        abort(404)
    return send_from_directory(FRONTEND_DIR, asset_name)


@app.post("/api/submit")
def api_submit():
    """Accept a consented submission from the same-origin page or Vercel relay."""
    public_origin = os.environ.get("HAS_WATCHING_PUBLIC_URL", "").rstrip("/")
    request_origin = request.headers.get("Origin", "").rstrip("/")
    same_origin_demo = bool(
        public_origin
        and request_origin
        and hmac.compare_digest(request_origin, public_origin)
    )

    if not same_origin_demo:
        api_token = os.environ.get("HAS_WATCHING_API_TOKEN", "")
        authorization = request.headers.get("Authorization", "")
        scheme, separator, supplied_token = authorization.partition(" ")
        if not api_token:
            status_code = 401 if public_origin else 503
            return jsonify({"error": "Unauthorized relay request."}), status_code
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
    """Run the loopback-only server behind the Cloudflare tunnel."""
    if not (
        os.environ.get("HAS_WATCHING_API_TOKEN")
        or os.environ.get("HAS_WATCHING_PUBLIC_URL")
    ):
        raise RuntimeError(
            "Run this server with run_kali_demo.sh or configure a relay token."
        )
    app.run(host="127.0.0.1", port=8081, debug=False, use_reloader=False)


if __name__ == "__main__":
    run_server()

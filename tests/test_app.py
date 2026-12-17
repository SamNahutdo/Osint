"""Automated tests for I Was Watching On You (HAS WATCHING)."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

import generator
import server


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path, monkeypatch):
    """Isolate JSON storage to a temporary directory for each test."""
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    sessions_file = data_dir / "sessions.json"
    locations_file = data_dir / "locations.json"
    config_file = data_dir / "config.json"

    sessions_file.write_text("{}", encoding="utf-8")
    locations_file.write_text("[]", encoding="utf-8")
    config_file.write_text(json.dumps({"host": "127.0.0.1", "port": 8080}), encoding="utf-8")

    monkeypatch.setattr(generator, "DATA_DIR", data_dir)
    monkeypatch.setattr(generator, "SESSIONS_FILE", sessions_file)
    monkeypatch.setattr(generator, "CONFIG_FILE", config_file)
    monkeypatch.setattr(server, "DATA_DIR", data_dir)
    monkeypatch.setattr(server, "LOCATIONS_FILE", locations_file)
    return data_dir


def test_create_and_validate_session():
    session = generator.create_session(title="Demo", theme="light", ttl_minutes=15)
    assert session["session_id"].startswith("HWS-")
    assert session["theme"] == "light"
    assert generator.is_session_valid(session) is True


def test_expired_session_is_invalid():
    session = generator.create_session(title="Expired Demo", theme="dark", ttl_minutes=10)
    session["expires_at"] = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
    assert generator.is_session_valid(session) is False


def test_consent_required_and_submission_recorded():
    session = generator.create_session(title="Consent Test", theme="dark", ttl_minutes=10)
    client = server.app.test_client()

    # Missing consent must be rejected
    resp_no_consent = client.post(
        "/api/submit",
        json={
            "session_id": session["session_id"],
            "latitude": 37.7749,
            "longitude": -122.4194,
            "accuracy": 12.5,
            "consent": False,
        },
    )
    assert resp_no_consent.status_code == 400

    # Valid consented submission must succeed
    resp_ok = client.post(
        "/api/submit",
        json={
            "session_id": session["session_id"],
            "latitude": 37.7749,
            "longitude": -122.4194,
            "accuracy": 12.5,
            "consent": True,
            "simulated": True,
        },
    )
    assert resp_ok.status_code == 201
    data = resp_ok.get_json()
    assert data["record"]["consent_status"] == "GRANTED"
    assert "google.com/maps" in data["record"]["google_maps_url"]
    assert "maps.apple.com" in data["record"]["apple_maps_url"]


def test_public_data_access_blocked():
    client = server.app.test_client()
    resp = client.get("/data/locations.json")
    assert resp.status_code == 403

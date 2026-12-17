"""Automated tests for I Was Watching On You (HAS WATCHING)."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

import generator
import main
import relay_server
import server


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path, monkeypatch):
    """Isolate JSON storage to a temporary directory for each test."""
    monkeypatch.delenv("HAS_WATCHING_API_TOKEN", raising=False)
    monkeypatch.delenv("HAS_WATCHING_PUBLIC_URL", raising=False)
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


def test_tls_paths_are_prompted_and_validated_for_current_run(tmp_path, monkeypatch):
    cert = tmp_path / "server.crt"
    key = tmp_path / "server.key"
    cert.write_text("test certificate", encoding="utf-8")
    key.write_text("test private key", encoding="utf-8")
    answers = iter([str(cert), str(key)])

    class TestSSLContext:
        def load_cert_chain(self, certfile, keyfile):
            assert certfile == str(cert)
            assert keyfile == str(key)

    monkeypatch.setattr(
        main.Prompt,
        "ask",
        lambda _prompt, default="": next(answers),
    )
    monkeypatch.setattr(
        main.ssl,
        "SSLContext",
        lambda _protocol: TestSSLContext(),
    )

    config = {"ssl_cert": "", "ssl_key": ""}
    assert main._configure_tls(config) == (str(cert.resolve()), str(key.resolve()))
    assert config == {"ssl_cert": "", "ssl_key": ""}


def test_public_demo_menu_requires_the_launcher_url(monkeypatch):
    printed = []
    monkeypatch.delenv("HAS_WATCHING_PUBLIC_URL", raising=False)
    monkeypatch.setattr(
        main.console,
        "print",
        lambda message, **_kwargs: printed.append(message),
    )

    main.action_open_public_demo()

    assert printed == ["[!] Start the public demo with: bash run_kali_demo.sh"]
    assert generator.load_sessions() == {}


def test_public_demo_menu_creates_session_link_when_none_is_active(monkeypatch):
    opened = []
    public_url = "https://demo.trycloudflare.com"
    monkeypatch.setenv("HAS_WATCHING_PUBLIC_URL", public_url)
    monkeypatch.setattr(
        main.webbrowser,
        "open",
        lambda url, new=0: opened.append((url, new)) or True,
    )
    monkeypatch.setattr(main.console, "print", lambda *_args, **_kwargs: None)

    main.action_open_public_demo()

    session = next(iter(generator.load_sessions().values()))
    assert opened == [
        (
            f"{public_url}/?session={session['session_id']}"
            f"&share={session['share_token']}",
            2,
        )
    ]


def test_public_demo_menu_uses_active_session_link(monkeypatch):
    public_url = "https://demo.trycloudflare.com"
    monkeypatch.setenv("HAS_WATCHING_PUBLIC_URL", public_url)
    session = generator.create_session(title="Public Test", theme="dark", ttl_minutes=10)
    opened = []
    monkeypatch.setattr(
        main.webbrowser,
        "open",
        lambda url, new=0: opened.append((url, new)) or True,
    )
    monkeypatch.setattr(main.console, "print", lambda *_args, **_kwargs: None)

    main.action_open_public_demo()

    assert opened == [
        (
            f"{public_url}/?session={session['session_id']}"
            f"&share={session['share_token']}",
            2,
        )
    ]


def test_relay_requires_token_and_explicit_session_share(monkeypatch):
    session = generator.create_session(title="Relay Test", theme="dark", ttl_minutes=10)
    token = "test-relay-token"
    monkeypatch.setenv("HAS_WATCHING_API_TOKEN", token)
    client = relay_server.app.test_client()
    payload = {
        "session_id": session["session_id"],
        "share_token": session["share_token"],
        "latitude": 37.7749,
        "longitude": -122.4194,
        "accuracy": 12.5,
        "consent": True,
        "share_confirmed": True,
    }

    unauthorized = client.post("/api/submit", json=payload)
    assert unauthorized.status_code == 401

    invalid_share = dict(payload, share_token="wrong-session-token")
    invalid_share_response = client.post(
        "/api/submit",
        json=invalid_share,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert invalid_share_response.status_code == 403

    response = client.post(
        "/api/submit",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
    assert response.get_json()["status"] == "recorded"

    payload["share_confirmed"] = False
    unconfirmed = client.post(
        "/api/submit",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert unconfirmed.status_code == 400


def test_relay_accepts_same_origin_submission_with_session_share_token(monkeypatch):
    session = generator.create_session(title="Direct Demo Test", theme="dark", ttl_minutes=10)
    public_url = "https://demo.trycloudflare.com"
    monkeypatch.setenv("HAS_WATCHING_PUBLIC_URL", public_url)
    client = relay_server.app.test_client()
    payload = {
        "session_id": session["session_id"],
        "share_token": session["share_token"],
        "latitude": 37.7749,
        "longitude": -122.4194,
        "accuracy": 12.5,
        "consent": True,
        "share_confirmed": True,
    }

    accepted = client.post(
        "/api/submit",
        json=payload,
        headers={"Origin": public_url},
    )
    cross_origin = client.post(
        "/api/submit",
        json=payload,
        headers={"Origin": "https://other.example"},
    )

    assert accepted.status_code == 201
    assert accepted.get_json()["status"] == "recorded"
    assert cross_origin.status_code == 401


def test_public_demo_serves_page_and_only_expected_assets():
    client = relay_server.app.test_client()

    page = client.get("/")
    script = client.get("/app.js")
    blocked_api_source = client.get("/api/submit.js")

    assert page.status_code == 200
    assert 'id="consent-dialog"' in page.get_data(as_text=True)
    assert script.status_code == 200
    assert blocked_api_source.status_code == 404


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


def test_location_page_shows_consent_dialog_before_browser_request():
    session = generator.create_session(title="Auto Share Test", theme="dark", ttl_minutes=10)
    client = server.app.test_client()

    response = client.get(f"/?session={session['session_id']}")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'id="consent-dialog"' in html
    assert "Your location. Your choice." in html
    assert "your browser's permission" in html
    assert "your one-time coordinates are sent" in html
    assert "choose a share button for this visit" in html
    assert "Request &amp; Share My Location" in html
    assert 'id="preview-panel"' not in html


def test_page_visit_is_logged_without_client_address(caplog):
    session = generator.create_session(title="Visit Test", theme="dark", ttl_minutes=10)
    client = server.app.test_client()

    with caplog.at_level("INFO", logger="server"):
        response = client.get(f"/?session={session['session_id']}")

    assert response.status_code == 200
    assert "VISIT" in caplog.text
    assert session["session_id"] in caplog.text
    assert "127.0.0.1" not in caplog.text


def test_consented_location_is_logged_without_client_address(caplog):
    session = generator.create_session(title="Location Test", theme="dark", ttl_minutes=10)
    client = server.app.test_client()

    with caplog.at_level("INFO", logger="server"):
        response = client.post(
            "/api/submit",
            json={
                "session_id": session["session_id"],
                "latitude": 37.7749,
                "longitude": -122.4194,
                "accuracy": 12.5,
                "consent": True,
            },
        )

    assert response.status_code == 201
    assert "CONSENTED_LOCATION" in caplog.text
    assert "37.7749" in caplog.text
    assert session["session_id"] in caplog.text
    assert "127.0.0.1" not in caplog.text

#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON="$ROOT_DIR/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
    echo "[-] Virtual environment is missing. Run ./install.sh first."
    exit 1
fi

for command_name in ngrok curl tail; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        echo "[-] Required command not found: $command_name"
        exit 1
    fi
done

LOG_DIR="$(mktemp -d)"
chmod 700 "$LOG_DIR"
NGROK_LOG="$LOG_DIR/ngrok.log"
NGROK_API_RESPONSE="$LOG_DIR/ngrok-endpoints.json"
RELAY_LOG="$LOG_DIR/relay.log"
NGROK_PID=""
RELAY_PID=""

cleanup() {
    local exit_code=$?
    trap - EXIT INT TERM

    if [[ -n "$RELAY_PID" ]] && kill -0 "$RELAY_PID" 2>/dev/null; then
        kill "$RELAY_PID" 2>/dev/null || true
    fi
    if [[ -n "$NGROK_PID" ]] && kill -0 "$NGROK_PID" 2>/dev/null; then
        kill "$NGROK_PID" 2>/dev/null || true
    fi
    if [[ -n "$RELAY_PID" ]]; then
        wait "$RELAY_PID" 2>/dev/null || true
    fi
    if [[ -n "$NGROK_PID" ]]; then
        wait "$NGROK_PID" 2>/dev/null || true
    fi
    rm -f -- "$NGROK_LOG" "$NGROK_API_RESPONSE" "$RELAY_LOG"
    rmdir -- "$LOG_DIR" 2>/dev/null || true
    exit "$exit_code"
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "[*] Starting the ngrok tunnel..."
ngrok http 8081 >"$NGROK_LOG" 2>&1 &
NGROK_PID=$!

PUBLIC_URL=""
for _ in {1..60}; do
    if ! kill -0 "$NGROK_PID" 2>/dev/null; then
        echo "[-] ngrok stopped before creating an endpoint:"
        tail -n 40 "$NGROK_LOG"
        exit 1
    fi
    if curl --silent --fail --max-time 1 \
        http://127.0.0.1:4040/api/endpoints \
        --output "$NGROK_API_RESPONSE"; then
        PUBLIC_URL="$(
            "$PYTHON" -c '
import json
import sys

endpoints = json.load(sys.stdin).get("endpoints", [])
for endpoint in endpoints:
    url = endpoint.get("url") or endpoint.get("public_url", "")
    if url.startswith("https://"):
        print(url)
        break
' < "$NGROK_API_RESPONSE" 2>/dev/null || true
        )"
    fi
    if [[ -n "$PUBLIC_URL" ]]; then
        break
    fi
    sleep 1
done

if [[ -z "$PUBLIC_URL" ]]; then
    echo "[-] Timed out waiting for ngrok to provide an HTTPS URL:"
    tail -n 40 "$NGROK_LOG"
    echo "[*] Confirm ngrok is installed and configured with your account authtoken."
    exit 1
fi

export HAS_WATCHING_PUBLIC_URL="$PUBLIC_URL"
echo "[+] Stable ngrok URL: $PUBLIC_URL"
echo "[*] Starting the consent-based demo and relay..."
"$PYTHON" relay_server.py >"$RELAY_LOG" 2>&1 &
RELAY_PID=$!

RELAY_READY=false
for _ in {1..20}; do
    if ! kill -0 "$RELAY_PID" 2>/dev/null; then
        echo "[-] The Kali relay stopped during startup:"
        tail -n 40 "$RELAY_LOG"
        exit 1
    fi
    if curl --silent --fail --max-time 1 http://127.0.0.1:8081/health >/dev/null 2>&1; then
        RELAY_READY=true
        break
    fi
    sleep 0.5
done

if [[ "$RELAY_READY" != true ]]; then
    echo "[-] The Kali relay did not become ready:"
    tail -n 40 "$RELAY_LOG"
    exit 1
fi

echo "[+] Relay is ready. Choose [05] in the menu to open a session link."
echo "[*] Visitors on the free ngrok plan may need to click its Visit screen once."
echo "[*] Press Ctrl+C or choose [00] to stop the menu, relay, and tunnel."
"$PYTHON" main.py

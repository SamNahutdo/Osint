#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON="$ROOT_DIR/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
    echo "[-] Virtual environment is missing. Run ./install.sh first."
    exit 1
fi

for command_name in cloudflared curl grep head tail; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        echo "[-] Required command not found: $command_name"
        exit 1
    fi
done

LOG_DIR="$(mktemp -d)"
chmod 700 "$LOG_DIR"
CLOUDFLARED_LOG="$LOG_DIR/cloudflared.log"
RELAY_LOG="$LOG_DIR/relay.log"
CLOUDFLARED_PID=""
RELAY_PID=""

cleanup() {
    local exit_code=$?
    trap - EXIT INT TERM

    if [[ -n "$RELAY_PID" ]] && kill -0 "$RELAY_PID" 2>/dev/null; then
        kill "$RELAY_PID" 2>/dev/null || true
    fi
    if [[ -n "$CLOUDFLARED_PID" ]] && kill -0 "$CLOUDFLARED_PID" 2>/dev/null; then
        kill "$CLOUDFLARED_PID" 2>/dev/null || true
    fi
    if [[ -n "$RELAY_PID" ]]; then
        wait "$RELAY_PID" 2>/dev/null || true
    fi
    if [[ -n "$CLOUDFLARED_PID" ]]; then
        wait "$CLOUDFLARED_PID" 2>/dev/null || true
    fi
    rm -f -- "$CLOUDFLARED_LOG" "$RELAY_LOG"
    rmdir -- "$LOG_DIR" 2>/dev/null || true
    exit "$exit_code"
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "[*] Starting a temporary Cloudflare Quick Tunnel..."
cloudflared tunnel --url http://127.0.0.1:8081 >"$CLOUDFLARED_LOG" 2>&1 &
CLOUDFLARED_PID=$!

PUBLIC_URL=""
for _ in {1..60}; do
    if ! kill -0 "$CLOUDFLARED_PID" 2>/dev/null; then
        echo "[-] cloudflared stopped before creating a tunnel:"
        tail -n 40 "$CLOUDFLARED_LOG"
        exit 1
    fi
    PUBLIC_URL="$(grep -Eo 'https://[[:alnum:]-]+\.trycloudflare\.com' "$CLOUDFLARED_LOG" | head -n 1 || true)"
    if [[ -n "$PUBLIC_URL" ]]; then
        break
    fi
    sleep 1
done

if [[ -z "$PUBLIC_URL" ]]; then
    echo "[-] Timed out waiting for Cloudflare to provide a URL:"
    tail -n 40 "$CLOUDFLARED_LOG"
    exit 1
fi

export HAS_WATCHING_PUBLIC_URL="$PUBLIC_URL"
echo "[+] Public URL: $PUBLIC_URL"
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

TUNNEL_CONNECTED=false
for _ in {1..30}; do
    if grep -Fq "Registered tunnel connection" "$CLOUDFLARED_LOG"; then
        TUNNEL_CONNECTED=true
        break
    fi
    if ! kill -0 "$CLOUDFLARED_PID" 2>/dev/null; then
        echo "[-] cloudflared stopped while connecting:"
        tail -n 40 "$CLOUDFLARED_LOG"
        exit 1
    fi
    sleep 1
done

if [[ "$TUNNEL_CONNECTED" != true ]]; then
    echo "[-] Cloudflare did not register a tunnel connection:"
    tail -n 40 "$CLOUDFLARED_LOG"
    exit 1
fi

echo "[+] Relay is ready. Choose [05] in the menu to open a session link."
echo "[*] Press Ctrl+C or choose [00] to stop the menu, relay, and tunnel."
"$PYTHON" main.py

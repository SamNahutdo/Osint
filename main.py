"""Terminal interface for I Was Watching On You (HAS WATCHING)."""

from __future__ import annotations

import csv
import ipaddress
import json
import socket
import ssl
import threading
import time
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pyfiglet
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table
from rich.text import Text

from generator import (
    DATA_DIR,
    create_session,
    is_session_valid,
    load_config,
    load_sessions,
)
from server import (
    LOCATIONS_FILE,
    clear_locations,
    load_locations,
    run_server,
)

console = Console()
_SERVER_THREAD: Optional[threading.Thread] = None
_SERVER_RUNNING = False
VERCEL_DEMO_URL = "https://dendejsds.vercel.app/"


def render_banner() -> None:
    """Render the Hound-inspired HAS WATCHING ASCII banner."""
    console.clear()
    width = max(40, min(console.size.width, 100))
    ascii_art = pyfiglet.figlet_format("HAS WATCHING", font="ansi_shadow", width=width)
    if not ascii_art.strip():
        ascii_art = pyfiglet.figlet_format("HAS WATCHING", font="big", width=width)

    console.print(Text(ascii_art.rstrip(), style="bold white"))
    console.print(Text("=" * min(width, 64), style="bold red"))
    console.print(
        Text(
            "I Was Watching On You Ver 1.0.0 - by Sam Nahutdo",
            style="bold yellow",
        )
    )
    console.print(
        Text(
            "Every Coordinate Tells a Story. | Platform: Kali Linux",
            style="bold green",
        )
    )
    console.print(
        Text(
            "Educational geolocation and privacy research framework for authorized demonstrations.\n",
            style="dim white",
        )
    )


def render_menu() -> None:
    """Display the main interactive menu."""
    menu_items = [
        ("[01]", "Create & Start Demonstration Website"),
        ("[02]", "Monitor Authorized Sessions"),
        ("[03]", "Manage Saved Records"),
        ("[04]", "About This Tool"),
        ("[05]", "Open Vercel Location Demo"),
        ("[00]", "Exit"),
    ]
    for code, label in menu_items:
        console.print(f"  [bold green]{code}[/bold green] [white]{label}[/white]")
    console.print()


def _lan_addresses() -> List[str]:
    """Return non-loopback IPv4 addresses for LAN sharing."""
    addresses = set()
    try:
        _, _, candidates = socket.gethostbyname_ex(socket.gethostname())
        for address in candidates:
            if not ipaddress.ip_address(address).is_loopback:
                addresses.add(address)
    except (OSError, ValueError):
        pass
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 80))
            address = probe.getsockname()[0]
            if not ipaddress.ip_address(address).is_loopback:
                addresses.add(address)
    except (OSError, ValueError):
        pass
    return sorted(addresses)


def _configure_tls(config: Dict[str, Any]) -> Optional[Tuple[str, str]]:
    """Prompt for and validate a trusted TLS certificate and private key."""
    cert_path = str(config.get("ssl_cert", "")).strip()
    key_path = str(config.get("ssl_key", "")).strip()
    cert = Path(cert_path).expanduser() if cert_path else None
    key = Path(key_path).expanduser() if key_path else None

    if cert is None or not cert.is_file() or key is None or not key.is_file():
        console.print(
            "[*] Enter paths to an existing trusted TLS certificate and matching private key.",
            style="cyan",
        )
        cert_path = Prompt.ask("TLS certificate file path", default=cert_path)
        key_path = Prompt.ask("TLS private key file path", default=key_path)
        cert = Path(cert_path).expanduser() if cert_path.strip() else None
        key = Path(key_path).expanduser() if key_path.strip() else None

    if cert is None or not cert.is_file() or key is None or not key.is_file():
        console.print(
            "[!] The certificate and private key files must both exist. "
            "No website was started.",
            style="yellow",
        )
        return None

    try:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(str(cert), str(key))
    except (OSError, ssl.SSLError, ValueError) as exc:
        console.print(
            f"[!] Could not load the TLS certificate/key pair: {exc}",
            style="yellow",
        )
        return None

    console.print("[+] Trusted HTTPS certificate validated for this run.", style="green")
    return str(cert.resolve()), str(key.resolve())


def action_start_demo() -> None:
    """[01] Create a session and start the consent-based demonstration site."""
    global _SERVER_THREAD, _SERVER_RUNNING
    if _SERVER_RUNNING and _SERVER_THREAD and _SERVER_THREAD.is_alive():
        console.print("[!] The demonstration website is already running.", style="yellow")
        return

    config = load_config()
    title = Prompt.ask(
        "Website title",
        default="Authorized Location Sharing Demonstration",
    )
    theme = Prompt.ask("Theme", choices=["dark", "light"], default="light")
    ttl = IntPrompt.ask("Session expiration (minutes)", default=30)
    audience = Prompt.ask(
        "Who can access it?",
        choices=["this computer", "local network"],
        default="this computer",
    )
    host = "127.0.0.1" if audience == "this computer" else "0.0.0.0"
    port = IntPrompt.ask("Bind port", default=int(config.get("port", 8080)))
    use_https = Confirm.ask(
        "Enable HTTPS? (required for browser location outside localhost)",
        default=audience == "local network",
    )
    tls_paths = None
    if audience == "local network" and use_https:
        tls_paths = _configure_tls(config)
        if tls_paths is None:
            return

    session = create_session(title=title, theme=theme, ttl_minutes=ttl)

    _SERVER_THREAD = threading.Thread(
        target=run_server,
        kwargs={
            "host": host,
            "port": port,
            "use_https": use_https,
            "ssl_cert": tls_paths[0] if tls_paths else None,
            "ssl_key": tls_paths[1] if tls_paths else None,
        },
        daemon=True,
    )
    _SERVER_THREAD.start()
    _SERVER_RUNNING = True
    scheme = "https" if use_https else "http"
    console.print(f"[+] Session created: {session['session_id']}", style="green")
    console.print(
        f"[*] Theme: {session['theme']} | Expires: {session['expires_at']}",
        style="cyan",
    )
    if audience == "this computer":
        urls = [f"{scheme}://127.0.0.1:{port}/?session={session['session_id']}"]
    else:
        urls = [
            f"{scheme}://{address}:{port}/?session={session['session_id']}"
            for address in _lan_addresses()
        ]
        if not urls:
            console.print(
                "[!] No LAN IPv4 address was found. Check your network connection.",
                style="yellow",
            )
    for url in urls:
        console.print(f"[+] Demonstration URL: {url}", style="bold green")
    vercel_url = (
        f"{VERCEL_DEMO_URL}?session={session['session_id']}"
        f"&share={session['share_token']}"
    )
    console.print(
        f"[*] Vercel participant link (after relay setup): {vercel_url}",
        style="cyan",
    )
    if audience == "local network":
        console.print(
            "[*] LAN mode is for devices on your local network only; "
            "do not expose this development server to the public internet.",
            style="cyan",
        )
        if not use_https:
            console.print(
                "[!] Browser location is unavailable over LAN HTTP; use simulated coordinates.",
                style="yellow",
            )
    if urls:
        webbrowser.open(urls[0])


def _build_dashboard_table() -> Table:
    """Build the Rich table for the live terminal dashboard."""
    records = load_locations()
    sessions = load_sessions()
    active_count = sum(1 for s in sessions.values() if is_session_valid(s))
    storage_ok = LOCATIONS_FILE.exists()

    table = Table(
        title=(
            f"HAS WATCHING Live Dashboard | Active Sessions: {active_count} | "
            f"JSON Storage: {'OK' if storage_ok else 'MISSING'}"
        ),
        border_style="red",
        expand=True,
    )
    table.add_column("Session ID", style="cyan", no_wrap=True)
    table.add_column("Lat, Lon", style="white")
    table.add_column("Accuracy", style="yellow")
    table.add_column("Consent", style="green")
    table.add_column("Maps", style="blue")
    table.add_column("Timestamp (UTC)", style="dim white")

    for rec in records[-10:]:
        coords = f"{rec['latitude']}, {rec['longitude']}"
        acc = f"{rec['accuracy']} m"
        maps_status = "Google / Apple" if rec.get("google_maps_url") else "Unavailable"
        table.add_row(
            str(rec.get("session_id", "-")),
            coords,
            acc,
            str(rec.get("consent_status", "-")),
            maps_status,
            str(rec.get("timestamp", "-"))[:19],
        )

    if not records:
        table.add_row("-", "Waiting for authorized submissions...", "-", "-", "-", "-")
    return table


def action_monitor_sessions() -> None:
    """[03] Monitor Authorized Sessions."""
    console.print("[*] Starting live dashboard. Press Ctrl+C to return to menu.", style="cyan")
    try:
        with Live(_build_dashboard_table(), console=console, refresh_per_second=1) as live:
            while True:
                time.sleep(1)
                live.update(_build_dashboard_table())
    except KeyboardInterrupt:
        console.print("\n[*] Returned from live dashboard.", style="cyan")


def action_view_records() -> None:
    """Display saved consented location records."""
    records = load_locations()
    if not records:
        console.print("[!] No saved JSON records found.", style="yellow")
        return

    table = Table(title="Saved Authorized Location Records", border_style="green", expand=True)
    table.add_column("#", style="dim")
    table.add_column("Session ID", style="cyan")
    table.add_column("Latitude", style="white")
    table.add_column("Longitude", style="white")
    table.add_column("Accuracy", style="yellow")
    table.add_column("Consent", style="green")
    table.add_column("Google Maps", style="blue")
    table.add_column("Apple Maps", style="blue")

    for i, rec in enumerate(records, start=1):
        table.add_row(
            str(i),
            str(rec.get("session_id", "")),
            str(rec.get("latitude", "")),
            str(rec.get("longitude", "")),
            f"{rec.get('accuracy', 0)} m",
            str(rec.get("consent_status", "")),
            str(rec.get("google_maps_url", "")),
            str(rec.get("apple_maps_url", "")),
        )
    console.print(table)


def action_export_records() -> None:
    """Export saved records."""
    records = load_locations()
    if not records:
        console.print("[!] No records available to export.", style="yellow")
        return

    fmt = Prompt.ask("Export format", choices=["json", "csv"], default="json")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_path = DATA_DIR / f"export_{stamp}.{fmt}"

    if fmt == "json":
        export_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    else:
        fieldnames = list(records[0].keys())
        with export_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

    console.print(f"[+] Exported {len(records)} record(s) to {export_path}", style="green")


def action_clear_records() -> None:
    """Clear saved records after confirmation."""
    if Confirm.ask("Clear all saved location records in data/locations.json?", default=False):
        clear_locations()
        console.print("[+] Saved location records cleared.", style="green")
    else:
        console.print("[*] Clear operation cancelled.", style="cyan")


def action_manage_records() -> None:
    """[03] View, export, or clear saved records."""
    choice = Prompt.ask(
        "Records",
        choices=["view", "export", "clear", "back"],
        default="view",
    )
    if choice == "view":
        action_view_records()
    elif choice == "export":
        action_export_records()
    elif choice == "clear":
        action_clear_records()


def action_about() -> None:
    """[04] About This Tool."""
    about_text = (
        "Project Name: I Was Watching On You\n"
        "Terminal Banner: HAS WATCHING\n"
        "Version: 1.0.0\n"
        "Developer: Sam Nahutdo\n"
        "Tagline: Every Coordinate Tells a Story.\n"
        "Purpose: Lightweight educational geolocation and privacy research framework.\n"
        "Security: Location is shared only after clear disclosure, an explicit visitor action, "
        "and browser permission. No visitor IP addresses are shown in the terminal."
    )
    console.print(Panel(about_text, title="About HAS WATCHING", border_style="yellow"))


def action_open_vercel_demo() -> None:
    """[05] Open Vercel with an active session-specific sharing link."""
    sessions = [
        session
        for session in load_sessions().values()
        if is_session_valid(session) and session.get("share_token")
    ]
    if sessions:
        sessions.sort(key=lambda session: session.get("created_at", ""), reverse=True)
        session = sessions[0]
    else:
        session = create_session(
            title="Vercel Location Sharing Demonstration",
            theme="light",
            ttl_minutes=30,
        )
        console.print(
            f"[+] Created Vercel session {session['session_id']} "
            f"(expires {session['expires_at']}).",
            style="green",
        )

    url = (
        f"{VERCEL_DEMO_URL}?session={session['session_id']}"
        f"&share={session['share_token']}"
    )

    if webbrowser.open(url, new=2):
        console.print(f"[+] Opened session-specific Vercel demo: {url}", style="green")
    else:
        console.print(
            "[!] Could not open a browser automatically. Open this URL manually:",
            style="yellow",
        )
        console.print(url, style="cyan")


def main() -> None:
    """Run the interactive CLI loop."""
    while True:
        render_banner()
        render_menu()
        choice = Prompt.ask("[bold green]HAS WATCHING >[/bold green]", default="00").strip()

        if choice in {"01", "1"}:
            action_start_demo()
        elif choice in {"02", "2"}:
            action_monitor_sessions()
        elif choice in {"03", "3"}:
            action_manage_records()
        elif choice in {"04", "4"}:
            action_about()
        elif choice in {"05", "5"}:
            action_open_vercel_demo()
        elif choice in {"00", "0"}:
            console.print("[*] Exiting HAS WATCHING. Goodbye.", style="cyan")
            break
        else:
            console.print("[-] Invalid option. Please choose 00-05.", style="red")

        Prompt.ask("\nPress Enter to continue", default="")


if __name__ == "__main__":
    main()

"""Terminal interface for I Was Watching On You (HAS WATCHING)."""

from __future__ import annotations

import csv
import json
import threading
import time
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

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
    build_map_urls,
    clear_locations,
    load_locations,
    run_server,
)

console = Console()
_SERVER_THREAD: Optional[threading.Thread] = None
_SERVER_RUNNING = False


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
        ("[01]", "Generate Demonstration Website"),
        ("[02]", "Start Local Server"),
        ("[03]", "Monitor Authorized Sessions"),
        ("[04]", "View Saved JSON Records"),
        ("[05]", "Open Google Maps"),
        ("[06]", "Open Apple Maps"),
        ("[07]", "Export Records"),
        ("[08]", "Clear Saved Records"),
        ("[09]", "About This Tool"),
        ("[00]", "Exit"),
    ]
    for code, label in menu_items:
        console.print(f"  [bold green]{code}[/bold green] [white]{label}[/white]")
    console.print()


def _select_record(records: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Prompt the operator to select a saved record or use the latest one."""
    if not records:
        console.print("[!] No saved location records found.", style="yellow")
        return None

    latest = records[-1]
    console.print(
        f"[*] Latest record: Session {latest['session_id']} "
        f"({latest['latitude']}, {latest['longitude']})",
        style="cyan",
    )
    if len(records) == 1:
        return latest

    idx = IntPrompt.ask(
        f"Enter record number (1-{len(records)})",
        default=len(records),
    )
    if 1 <= idx <= len(records):
        return records[idx - 1]
    console.print("[-] Invalid record selection.", style="red")
    return None


def action_generate_website() -> None:
    """[01] Generate Demonstration Website."""
    console.print("[*] Configuring educational demonstration website...", style="cyan")
    title = Prompt.ask(
        "Website title",
        default="Authorized Location Sharing Demonstration",
    )
    theme = Prompt.ask("Theme", choices=["dark", "light"], default="dark")
    ttl = IntPrompt.ask("Session expiration (minutes)", default=30)

    session = create_session(title=title, theme=theme, ttl_minutes=ttl)
    config = load_config()
    scheme = "https" if config.get("use_https") else "http"
    host = config.get("host", "127.0.0.1")
    port = config.get("port", 8080)
    url = f"{scheme}://{host}:{port}/?session={session['session_id']}"

    console.print(f"[+] Session created: {session['session_id']}", style="green")
    console.print(f"[*] Theme: {session['theme']} | Expires: {session['expires_at']}", style="cyan")
    console.print(f"[+] Demonstration URL: {url}", style="bold green")


def action_start_server() -> None:
    """[02] Start Local Server."""
    global _SERVER_THREAD, _SERVER_RUNNING
    if _SERVER_RUNNING and _SERVER_THREAD and _SERVER_THREAD.is_alive():
        console.print("[!] Local server is already running in the background.", style="yellow")
        return

    config = load_config()
    host = Prompt.ask("Bind host", default=str(config.get("host", "127.0.0.1")))
    port = IntPrompt.ask("Bind port", default=int(config.get("port", 8080)))
    use_https = Confirm.ask("Enable HTTPS (for authorized non-localhost testing)?", default=False)

    _SERVER_THREAD = threading.Thread(
        target=run_server,
        kwargs={"host": host, "port": port, "use_https": use_https},
        daemon=True,
    )
    _SERVER_THREAD.start()
    _SERVER_RUNNING = True
    scheme = "https" if use_https else "http"
    console.print(f"[+] Server started at {scheme}://{host}:{port}", style="green")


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
    """[04] View Saved JSON Records."""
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


def action_open_maps(provider: str) -> None:
    """[05] Open Google Maps / [06] Open Apple Maps."""
    records = load_locations()
    rec = _select_record(records)
    if not rec:
        return

    google_url, apple_url = build_map_urls(float(rec["latitude"]), float(rec["longitude"]))
    url = google_url if provider == "google" else apple_url
    label = "Google Maps" if provider == "google" else "Apple Maps"

    console.print(f"[*] {label} URL: {url}", style="cyan")
    if Confirm.ask(f"Open {label} in default browser?", default=True):
        webbrowser.open(url)
        console.print(f"[+] Opened {label}.", style="green")


def action_export_records() -> None:
    """[07] Export Records."""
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
    """[08] Clear Saved Records."""
    if Confirm.ask("Clear all saved location records in data/locations.json?", default=False):
        clear_locations()
        console.print("[+] Saved location records cleared.", style="green")
    else:
        console.print("[*] Clear operation cancelled.", style="cyan")


def action_about() -> None:
    """[09] About This Tool."""
    about_text = (
        "Project Name: I Was Watching On You\n"
        "Terminal Banner: HAS WATCHING\n"
        "Version: 1.0.0\n"
        "Developer: Sam Nahutdo\n"
        "Tagline: Every Coordinate Tells a Story.\n"
        "Purpose: Lightweight educational geolocation and privacy research framework.\n"
        "Security: Localhost by default, explicit participant consent, expiring sessions, "
        "no hidden tracking."
    )
    console.print(Panel(about_text, title="About HAS WATCHING", border_style="yellow"))


def main() -> None:
    """Run the interactive CLI loop."""
    while True:
        render_banner()
        render_menu()
        choice = Prompt.ask("[bold green]HAS WATCHING >[/bold green]", default="00").strip()

        if choice in {"01", "1"}:
            action_generate_website()
        elif choice in {"02", "2"}:
            action_start_server()
        elif choice in {"03", "3"}:
            action_monitor_sessions()
        elif choice in {"04", "4"}:
            action_view_records()
        elif choice in {"05", "5"}:
            action_open_maps("google")
        elif choice in {"06", "6"}:
            action_open_maps("apple")
        elif choice in {"07", "7"}:
            action_export_records()
        elif choice in {"08", "8"}:
            action_clear_records()
        elif choice in {"09", "9"}:
            action_about()
        elif choice in {"00", "0"}:
            console.print("[*] Exiting HAS WATCHING. Goodbye.", style="cyan")
            break
        else:
            console.print("[-] Invalid option. Please choose 00-09.", style="red")

        Prompt.ask("\nPress Enter to continue", default="")


if __name__ == "__main__":
    main()

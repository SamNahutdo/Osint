# I Was Watching On You (`HAS WATCHING`)

**Version:** 1.0.0  
**Developer:** Sam Nahutdo  
**Tagline:** Every Coordinate Tells a Story.  
**Platform:** Kali Linux (compatible with Ubuntu and Windows)

A lightweight, terminal-based educational geolocation and privacy research framework.

## Features

- **Terminal Interface:** Built with `pyfiglet` and `rich`, featuring the `HAS WATCHING` banner, color-coded status indicators (`[+]`, `[*]`, `[!]`, `[-]`), and an interactive numbered menu (`[01]`–`[09]`, `[00]`).
- **Website Generator:** Creates expiring, consent-first demonstration pages with customizable title, dark/light theme, and responsive layout.
- **Geolocation Demonstration:** Supports both voluntary one-time browser Geolocation API requests (with preview and explicit confirmation) and simulated coordinates.
- **Map Integration:** Generates Google Maps and Apple Maps URLs and opens them from the terminal menu.
- **Protected JSON Storage:** Stores records in `data/locations.json`, sessions in `data/sessions.json`, and settings in `data/config.json`, with `/data/*` blocked from public HTTP access.
- **Live Terminal Dashboard:** Displays incoming authorized submissions, accuracy, session status, map availability, and JSON storage status in real time.

## Installation (Kali Linux / Ubuntu)

```bash
chmod +x install.sh
./install.sh
source .venv/bin/activate
python3 main.py
```

## Windows Quick Start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Running Tests

```bash
pytest -v
```

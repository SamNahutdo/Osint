# I Was Watching On You (`HAS WATCHING`)

**Version:** 1.0.0  
**Developer:** Sam Nahutdo  
**Tagline:** Every Coordinate Tells a Story.  
**Platform:** Kali Linux (compatible with Ubuntu and Windows)

A lightweight, terminal-based educational geolocation and privacy research framework.

## Features

- **Terminal Interface:** Built with `pyfiglet` and `rich`, featuring the `HAS WATCHING` banner and a compact menu for starting the website, monitoring sessions, managing records, and viewing project information.
- **Website Generator:** Creates expiring, consent-first demonstration pages with customizable title, dark/light theme, and responsive layout.
- **Geolocation Demonstration:** Supports both voluntary one-time browser Geolocation API requests (with preview and explicit confirmation) and simulated coordinates.
- **Map Integration:** Saves Google Maps and Apple Maps links with each consented record.
- **Protected JSON Storage:** Stores records in `data/locations.json`, sessions in `data/sessions.json`, and settings in `data/config.json`, with `/data/*` blocked from public HTTP access.
- **Terminal Activity:** Logs demonstration-page visits and consented location submissions without displaying visitor IP addresses.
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

Choose **local network** when starting the website to make it reachable by devices on the same network. This development server is not intended for public-internet exposure. Browsers allow location requests only on localhost or a trusted HTTPS origin; for LAN geolocation testing, configure a certificate trusted by the participating devices in `data/config.json` (`ssl_cert` and `ssl_key`). The certificate must be valid for the LAN hostname or IP address. If you choose HTTP, use simulated coordinates; browsers block location access on non-secure LAN pages.

The terminal reports a page visit when the page loads. Coordinates are reported and saved only after the visitor checks the consent box, grants browser permission, reviews the preview, and confirms sharing. Delete saved records after the demonstration using **Manage Saved Records**.

## Running Tests

```bash
pytest -v
```

<div align="center">

<img src="./image/image.png" alt="HAS WATCHING terminal menu" width="100%">

## What it does

| Feature | Description |
| --- | --- |
| Demonstration website | Creates a responsive, expiring page with a dark or light theme. |
| Voluntary location test | Shows a consent dialog first; the browser's native permission prompt opens only after the visitor chooses to share. |
| Simulation mode | Shares sample coordinates instead of requesting the visitor's real location. |
| Terminal activity | Reports page visits and confirmed location submissions without displaying visitor IP addresses. |
| Session dashboard | Shows authorized submissions and session status in the terminal. |
| Saved records | Stores consented submissions locally and supports viewing, exporting, or clearing them. |

## Main menu guide

| Menu option | What it does |
| --- | --- |
| **[01] Create & Start Demonstration Website** | Starts the local Flask demo on Kali. Choose **this computer** for localhost or **local network** for devices on the same LAN. |
| **[02] Monitor Authorized Sessions** | Opens the live terminal dashboard for sessions and location submissions received by the Kali Flask demo. |
| **[03] Manage Saved Records** | View, export, or clear records saved by the Kali Flask demo. Clearing asks for confirmation. |
| **[04] About This Tool** | Shows a short description and privacy note. The full usage instructions are in this README. |
| **[05] Open Public Location Demo** | Opens the session-specific public link provided by `run_kali_demo.sh`. After the visitor chooses **Allow location** and grants browser permission, the one-time location is sent to Kali. |
| **[00] Exit** | Closes the terminal menu. |

### Location example

This screenshot is an example of the Kali terminal dashboard showing location
records submitted to the Flask demo after the visitor's consent flow. It is not
a screenshot of the public participant webpage.
<!--
<img src="./image/sample.png" alt="Example Kali terminal dashboard showing consented location records" width="100%">
-->
## Run it

### Kali Linux / Ubuntu

```bash
chmod +x install.sh
./install.sh
bash run_kali_demo.sh
```

Install ngrok and create a free account if needed. Configure the account
authtoken once without putting it in your shell history:

```bash
read -rsp "Paste ngrok authtoken: " NGROK_AUTHTOKEN; echo
ngrok config add-authtoken "$NGROK_AUTHTOKEN"
unset NGROK_AUTHTOKEN
```

Keep the token private. The launcher starts the public demo, relay, and tunnel
from one terminal; keep that terminal open while testing.

### Windows

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## How to use the localhost demo

1. Start the program with `python3 main.py` (or `python main.py` on Windows).
2. Select **[01] Create & Start Demonstration Website**.
3. Enter a page title, theme, and session duration. Select **this computer** to
   bind the site to `127.0.0.1` (localhost), so it is available only on Kali.
4. Choose a port. For localhost, leave HTTPS off: browsers treat `localhost` as
   a secure context for location, so a TLS certificate is not needed. The
   program opens the page in Kali's browser and prints the session URL.
5. To test from other devices on your Wi-Fi/LAN, select **local network** instead.
   This is not localhost-only. For real browser geolocation over the LAN, enable
   HTTPS and provide an existing trusted certificate and matching private key
   when prompted. The app validates and uses them for that run without saving
   the paths. Without a trusted certificate, use HTTP for simulated-coordinate
   testing only. Share the URL only with participants who agreed to the test.
6. On a participant's device, open the local Flask URL and read the consent
   dialog. Choose **Allow location** to open the browser's native permission
   prompt; choosing **Allow** there sends the one-time location for that visit.
   If browser permission was already granted, the browser may skip its prompt.
   **Not now** or denying permission sends no real coordinates.
7. Watch the terminal for page-visit and consented-submission messages. Select
   **[02] Monitor Authorized Sessions** to view the saved-submission dashboard.
   Use **[03] Manage Saved Records** to view, export, or clear records.
8. Select **[00] Exit** when finished. Clear the saved records after the test if
   they are no longer needed.

To share publicly from Kali, start `bash run_kali_demo.sh`, then select **[05]**
and share the session-specific link printed in the terminal with an intended
participant. The visitor sees a disclosure, chooses **Allow location**, and
grants browser permission; that action sends one location to Kali. The public
host name is assigned to your ngrok account and stays stable across restarts.
Option **[05]** prints the session-specific participant link. This path does
not require Vercel or a custom domain.

## Update an existing clone

To download updates that have been pushed to GitHub, open a terminal in the
cloned repository and run:

```bash
git status
git pull --ff-only origin main
```

Save or stash any local changes before pulling. If an update changes Python
dependencies, refresh the virtual environment and restart the app:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Location and network requirements

- Browsers allow location requests on `localhost` or a **trusted HTTPS** origin.
- For real geolocation over a LAN, configure a certificate trusted by the
  participating devices in `data/config.json` using `ssl_cert` and `ssl_key`.
  The certificate must be valid for the LAN hostname or IP address.
- LAN HTTP can be used for page and simulated-coordinate testing, but browsers
  block real location requests on non-secure LAN pages.
- The public launcher binds the consent-based website and relay to loopback on
  port 8081 and exposes that service through ngrok. Do not
  expose the Flask development server on port 8080 to the public internet.

## Visitor flow

1. The visitor reads what data will be saved and who can see it.
2. The visitor chooses **Allow location** in the consent dialog to open the
   browser prompt. If they choose **Allow** there, the one-time location is sent
   immediately. When permission was already granted, the browser can skip its
   prompt but this choice still initiates a one-time share. Choosing **Not now**
   or denying browser permission sends no real coordinates.
3. Alternatively, **Use simulated data** submits sample coordinates without
   requesting browser location. If permission was previously granted, the
   browser may not show another prompt; the visitor must still choose to share
   for that visit.
4. The terminal reports the submission. Records are stored on the demonstration
   host in `data/locations.json`.

Page visits are logged without displaying client IP addresses. Location records
remain on the host until cleared; use **Manage Saved Records** after testing to
remove them.

## Tests

```bash
pytest -v
```

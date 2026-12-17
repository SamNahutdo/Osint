<div align="center">

<img src="./image.png" alt="HAS WATCHING terminal interface" width="100%">

## What it does

| Feature | Description |
| --- | --- |
| Demonstration website | Creates a responsive, expiring page with a dark or light theme. |
| Voluntary location test | Sends a one-time browser location only after the visitor clicks the share button and grants browser permission. |
| Simulation mode | Shares sample coordinates instead of requesting the visitor's real location. |
| Terminal activity | Reports page visits and confirmed location submissions without displaying visitor IP addresses. |
| Session dashboard | Shows authorized submissions and session status in the terminal. |
| Saved records | Stores consented submissions locally and supports viewing, exporting, or clearing them. |

## Run it

### Kali Linux / Ubuntu

```bash
chmod +x install.sh
./install.sh
source .venv/bin/activate
python3 main.py
```

### Windows

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## How to use it

1. Start the program with `python3 main.py` (or `python main.py` on Windows).
2. Select **[01] Create & Start Demonstration Website**.
3. Enter a page title, theme, and session duration. Choose **this computer** for
   a local test or **local network** to share it with devices on the same
   Wi-Fi/LAN.
4. Choose a port and whether to enable HTTPS. For LAN HTTPS, enter the paths to
   an existing trusted certificate and matching private key when prompted. The
   app validates them and uses them for this run without saving the paths. It
   then opens the page in the operator's browser and prints the session URL in
   the terminal. Share that URL only with participants who agreed to the test.
5. On a participant's device, open the URL and read the consent notice. For a
   real location, they click **Allow & Share My Location** and grant the browser
   request; the location is then submitted immediately. To avoid sharing real
   coordinates, they can click **Share Simulated Coordinates** instead.
6. Watch the terminal for page-visit and consented-submission messages. Select
   **[02] Monitor Authorized Sessions** to view the saved-submission dashboard.
   Use **[03] Manage Saved Records** to view, export, or clear records.
7. Select **[00] Exit** when finished. Clear the saved records after the test if
   they are no longer needed.

The certificate must be trusted by participant devices and valid for the LAN
hostname or IP address. If you do not have a trusted certificate and key, use
HTTP with simulated coordinates for LAN tests; the app does not generate or
install certificates.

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
- This is a development server for local demonstrations. Do not expose it to the
  public internet.

## Visitor flow

1. The visitor reads what data will be saved and who can see it.
2. To share real coordinates, they click **Allow & Share My Location**. The
   browser prompts for permission; granting it sends the one-time location
   immediately. Denying permission sends no real coordinates.
3. Alternatively, clicking **Share Simulated Coordinates** submits sample data
   without requesting browser location.
4. The terminal reports the submission. Records are stored on the demonstration
   host in `data/locations.json`.

Page visits are logged without displaying client IP addresses. Location records
remain on the host until cleared; use **Manage Saved Records** after testing to
remove them.

## Tests

```bash
pytest -v
```

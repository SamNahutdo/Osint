<div align="center">

<img src="./image.png" alt="HAS WATCHING terminal interface" width="100%">

# HAS WATCHING

### I Was Watching On You

**Consent-based geolocation and privacy demonstrations**

Educational use only · Kali Linux · Ubuntu · Windows

</div>

> **Consent comes first.** This project does not collect a visitor's location just
> because they open the page. A visitor must opt in, grant browser permission,
> review the location preview, and confirm sharing.

## Terminal preview

```text
$ python3 main.py

  [01] Create & Start Demonstration Website
  [02] Monitor Authorized Sessions
  [03] Manage Saved Records
  [04] About This Tool
  [00] Exit

  HAS WATCHING >
```

## What it does

| Feature | Description |
| --- | --- |
| Demonstration website | Creates a responsive, expiring page with a dark or light theme. |
| Voluntary location test | Requests browser location only after the visitor opts in; shows a preview before submission. |
| Simulation mode | Lets you test the flow with sample coordinates instead of a real location. |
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
4. Choose a port and whether to enable HTTPS. The program opens the page in the
   operator's browser and prints the session URL in the terminal. In LAN mode,
   share that URL only with participants who have agreed to the test.
5. On a participant's device, open the URL and read the consent notice. They can
   select simulated coordinates, or opt in to a real location request, grant
   browser permission, review the preview, and press **Confirm & Share
   Location**.
6. Watch the terminal for page-visit and consented-submission messages. Select
   **[02] Monitor Authorized Sessions** to view the saved-submission dashboard.
   Use **[03] Manage Saved Records** to view, export, or clear records.
7. Select **[00] Exit** when finished. Clear the saved records after the test if
   they are no longer needed.

For real geolocation from LAN devices, configure trusted certificate and key
paths as `ssl_cert` and `ssl_key` in `data/config.json` before starting with
HTTPS enabled. Without trusted HTTPS, use simulated coordinates for LAN tests.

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

1. The visitor sees what information the demonstration will save.
2. They check the consent box and choose whether to request real or simulated
   coordinates.
3. If they choose real coordinates, the browser asks for location permission.
4. They review the location preview and explicitly confirm submission.
5. The terminal reports the confirmed submission. Records are stored on the
   demonstration host in `data/locations.json`.

Page visits are logged without displaying client IP addresses. Location records
remain on the host until cleared; use **Manage Saved Records** after testing to
remove them.

## Tests

```bash
pytest -v
```

# Vercel Location Demo and Kali Relay

The page uses Vercel HTTPS and a serverless API relay to send a one-time
location to Kali after the visitor reads the disclosure, chooses
**Allow location**, and grants browser permission. The relay's shared secret
stays in server environment variables and is not included in browser code.

## Deploy to Vercel

1. Import this repository as a **new Vercel project**.
2. Set **Root Directory** to `frontend-website`.
3. Use the **Other** framework preset. Leave the build command empty and use
   `.` as the output directory if Vercel asks for one.
4. Add these environment variables in the Vercel project settings:
   - `KALI_API_URL`: the public HTTPS URL of the Kali relay tunnel (no path).
   - `KALI_API_TOKEN`: the secret token configured on Kali.
5. Deploy or redeploy after adding the variables. Vercel provides HTTPS for the
   page and runs the API route in `api/submit.js`.

The repository root has a separate `vercel.json` for the Flask app. Selecting
this subfolder as the Vercel project root keeps this site and its API separate.

## Start the Kali side

1. In one Kali terminal, run `python3 main.py` and select **[05]**. It creates
   or reuses an active session and opens the session-specific Vercel link.
   Share that link only with the intended participants.
2. Generate a long token if you do not already have one:

```bash
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
```

3. In a second terminal, set the same token used for Vercel in `HAS_WATCHING_API_TOKEN` and
   start the API-only relay:

```bash
export HAS_WATCHING_API_TOKEN='paste-the-generated-token-here'
python3 relay_server.py
```

The relay listens only on `127.0.0.1:8081`, requires the token, validates the
active session and its share token, and writes records to Kali's
`data/locations.json`. Do not tunnel port 8080 or expose the Flask development
server directly.

4. In a third terminal, use a tunnel provider to expose **only** the relay port
   over HTTPS. For a temporary Cloudflare Quick Tunnel, for example:

```bash
cloudflared tunnel --url http://127.0.0.1:8081
```

Copy the HTTPS URL it prints into Vercel's `KALI_API_URL` setting. Quick Tunnel
URLs change when restarted; update the Vercel variable and redeploy if that
happens. Keep the relay and tunnel running while testing.
5. Set the exact same token as `KALI_API_TOKEN` in Vercel, then redeploy. Keep
   the active session link from step 1.
6. Select **[02] Monitor Authorized Sessions** in Kali to view submissions.
   Use **[03] Manage Saved Records** to export or clear the saved coordinates.

## Visitor privacy

- The page explains that coordinates and accuracy will be sent to the Kali
  operator and saved there until cleared.
- The visitor must choose **Allow location** and grant browser permission.
  The one-time reading is sent after that choice. Denying permission or
  choosing **Not now** sends nothing.
- **Show sample coordinates** is simulated and remains in the visitor's
  browser; it is not uploaded.
- The Vercel link contains a session share token. Treat it as an invitation and
  share it only with intended participants.
- Do not use this demo to collect anyone's location without their informed,
  explicit permission.

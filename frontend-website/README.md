# Kali Public Location Demo

This page is served by Kali through a Cloudflare Quick Tunnel. Vercel and a
Cloudflare-managed domain are not required.

## One-time setup

1. Install the project dependencies with `./install.sh`.
2. Install `cloudflared` if it is not already available on Kali.

## Run the public demo

From the repository folder, run this single command:

```bash
bash run_kali_demo.sh
```

The launcher starts the temporary tunnel, the loopback-only website and relay,
and then the terminal menu. Choose **[05]** to create or reuse a session and
open its participant link. Choose **[02]** to view submissions. Keep the
launcher running while participants test; pressing **Ctrl+C** or choosing
**[00]** stops the services.

Quick Tunnel URLs change each time the launcher starts. The menu prints a new
session-specific link for that run; no Vercel environment variable needs to be
updated.

## Visitor privacy

- The page discloses that location and accuracy are sent to the Kali operator.
- A visitor must choose **Allow location** and grant the browser's location
  permission. Choosing **Not now** or denying permission sends no real
  coordinates.
- **Show sample coordinates** stays in the visitor's browser and is not
  uploaded.
- The session-specific link contains a share token. Share it only with
  participants who have agreed to the demonstration.
- Clear saved records after the test if they are no longer needed.

# Kali Public Location Demo

This page is served by Kali through ngrok. Vercel and a custom domain are not
required.

## One-time setup

1. Install the project dependencies with `./install.sh`.
2. Create a free ngrok account and install the ngrok agent on Kali.
3. Configure the account authtoken once:

```bash
read -rsp "Paste ngrok authtoken: " NGROK_AUTHTOKEN; echo
ngrok config add-authtoken "$NGROK_AUTHTOKEN"
unset NGROK_AUTHTOKEN
```

Keep the authtoken private. It is stored in ngrok's user configuration, not in
this repository.

## Run the public demo

From the repository folder, run this single command:

```bash
bash run_kali_demo.sh
```

The launcher starts the tunnel, the loopback-only website and relay, and then
the terminal menu. Choose **[05]** to create or reuse a session and open its
participant link. Choose **[02]** to view submissions. Keep the launcher
running while participants test; pressing **Ctrl+C** or choosing **[00]**
stops the services.

The free ngrok account provides an assigned hostname that stays the same across
restarts. The menu prints a session-specific link; no Vercel environment
variable needs to be updated. Visitors on ngrok's free plan must click its
**Visit** screen before the demo page opens.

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

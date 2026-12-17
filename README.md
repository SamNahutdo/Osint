<div align="center">

<img src="./image/Real-redacted.png" alt="HAS WATCHING menu with the session link hidden" width="100%">

</div>

# HAS WATCHING

A consent-based location demo for authorized tests.

## Menu

| Option | Description |
| --- | --- |
| **01** | Start a local or LAN demo. |
| **02** | View received submissions. |
| **03** | View, export, or clear saved records. |
| **04** | Read the privacy note. |
| **05** | Open a public session link. |
| **00** | Exit. |

## First-time Kali setup

### Clone and install the project

```bash
git clone https://github.com/SamNahutdo/Osint.git
cd Osint
chmod +x install.sh
./install.sh
```

If `~/Osint` already exists, skip cloning and follow **Update an existing clone**.

### Install ngrok

Create a free ngrok account, then add its Debian package repository:

```bash
curl -sSL https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update
sudo apt install -y ngrok
```

Configure your account token once. Run the first command by itself, paste your
token at the hidden prompt, and press Enter. Do not share the token.

```bash
read -rsp "Paste ngrok authtoken: " NGROK_AUTHTOKEN; echo
ngrok config add-authtoken "$NGROK_AUTHTOKEN"
unset NGROK_AUTHTOKEN
```

## Run the public demo

Run this from the project folder in **one Kali terminal**:

```bash
bash run_kali_demo.sh
```

Choose **05** to open the participant link. Choose **02** to view submissions.
Keep the terminal open while testing; press **Ctrl+C** or choose **00** to stop.
No Vercel setup or custom domain is needed.

### Optional: use the Vercel website

For Vercel to forward submissions to Kali, set `KALI_API_URL` to your ngrok
HTTPS base URL and `KALI_API_TOKEN` in Vercel. On Kali,
`HAS_WATCHING_API_TOKEN` must have the same value. The direct ngrok setup above
does not need this relay token.

Enter the relay token each time you open a new Kali terminal, then start the
demo:

```bash
read -rsp "Vercel relay token: " HAS_WATCHING_API_TOKEN; echo
export HAS_WATCHING_API_TOKEN
bash run_kali_demo.sh
```

Keep the terminal open while testing. Option **05** still creates an ngrok
session link; to use Vercel, replace its ngrok host with your Vercel host and
keep the `?session=...&share=...` query unchanged. Unset the token after stopping:
`unset HAS_WATCHING_API_TOKEN`.

## Participant instructions

1. Open the link in Chrome, Firefox, or Safari. **Do not use Messenger's or
   another app's in-app browser**; it may block or time out location access.
2. On ngrok's free-plan warning, tap **Visit** to continue.
3. Read the disclosure, choose **Allow & share location**, then allow location
   in the browser and device settings.

The demo sends one reading only after the visitor chooses to share and grants
permission. **Show sample coordinates** displays fake coordinates in the
browser only; it does not send them. The session link contains a share token,
so share it only with invited participants.

## Update an existing clone

```bash
cd ~/Osint
git status
git pull --ff-only origin main
```

If dependencies changed, refresh the virtual environment:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Then start the demo with `bash run_kali_demo.sh`.

## Saved data

Submissions are stored in `data/locations.json` until cleared. Use menu option
**03** to export or remove saved records.

<!--
Blur the location in data.png before publishing this example.
![Example of collected data](./image/data.png)
-->

## Tests

```bash
pytest -q
```

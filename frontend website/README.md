# Vercel Frontend Sample

This folder is a standalone, static geolocation-permission demo. It does not
need Python, a build step, or a TLS certificate file.

## Deploy to Vercel

1. Import this repository as a **new Vercel project**.
2. Set **Root Directory** to `frontend website`.
3. Use the **Other** framework preset. Leave the build command empty and use
   `.` as the output directory if Vercel asks for one.
4. Deploy. Vercel provides HTTPS for the hosted site.

The repository root has a separate `vercel.json` for the Flask app. Selecting
this subfolder as the Vercel project root keeps this static sample separate.

## Try it locally

From this folder, run:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000`. Browsers treat localhost as a secure context
for geolocation testing.

## Privacy behavior

- The page opens with a consent dialog.
- **Allow location** opens the browser's real permission prompt.
- If permission is granted, one reading is shown in this page. **Not now** or
  denying permission shares no real location.
- The sample does not make network requests, store coordinates, or connect to
  the Kali terminal. It is a frontend-only test.

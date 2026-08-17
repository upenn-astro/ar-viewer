# AR Viewer

A web-based augmented reality experience built for astrophysics public outreach. Point a phone or tablet camera at a printed poster or image set, and the app overlays labels and information about each target object as you scan it.

Built with [A-Frame](https://aframe.io/) and [MindAR](https://hiukim.github.io/mind-ar-js-doc/) for image tracking, with a small [FastAPI](https://fastapi.tiangolo.com/) backend serving target metadata.

**Developed by:** Talen Sun, Mathew Madhavacheril, and Josh Borrow

---

## How it works

1. The user opens the page in a mobile browser and grants camera access.
2. `index.html` renders an A-Frame scene using the `mindar-image` component, which tracks a compiled image target file (`content/targets.mind`) against the live camera feed.
3. Each trackable region of the source image is represented by an `<a-entity>` with a `mindar-image-target` index. The entity's `data-*` attributes (title, description, image, caption) are filled in server-side by Jinja from `app_memory`.
4. `static/ar_system.js` listens for `targetFound` / `targetLost` events on each entity and shows/hides a popup card with the target's name, description, and optional image + caption. Popup images are prefetched and pre-decoded on page load, and retried with backoff if a request fails, so scanning back and forth between targets is fast and latency free. A pin button in the popup's corner lets the user lock the current description on screen even after looking away from the target, so they can read it without holding the camera steady the whole time; scanning a different target automatically unpins it (the user has to press the button again to lock the new one in place).
5. `app.py` (FastAPI) loads every JSON file from the active content pack's `details/` folder into memory at startup, in alphabetical order — index 0, 1, 2... — matching the alphabetical order `build_targets.js` assigned when compiling that pack's `targets/` photos into `targets.mind`. It also computes each target's aspect ratio directly from its real photo in `targets/`, so the AR tracking plane is sized correctly without anyone hand-entering a `height` value. It serves `index.html` at `/` and exposes target details as JSON at `/details/{target_id}`.

## Source code vs. content packs

The source code in this repo is exhibit-agnostic — it has no knowledge of any specific poster or exhibit baked in. All exhibit-specific data lives in a **content pack**: a self-contained folder the app reads via the `AR_PATH` environment variable. This split means:

- The same codebase can serve any exhibit without code changes.
- Multiple exhibits can run simultaneously, each as its own process/container, just by pointing each at a different content pack and port.

```
.
├── app.py                          # FastAPI app: serves index.html and the details API
├── index.html                      # AR scene, welcome modal, popup UI (Jinja template)
├── build_targets.js                # Compiles a content pack's targets/ photos into targets.mind
├── request_logging_db.py           # Optional request logging
├── request_log_report.py           # Reporting for logged requests
├── static/
│   └── ar_system.js                # Client-side logic (popup show/hide, image prefetch/load/retry) -- code, not content
├── mindar_src/                     # MindAR's compiler, used by build_targets.js
│
└── content/                        # Content packs (one folder per exhibit)
    ├── act_so/
    │   ├── details/                # <target_id>.json -- name, description, image, caption
    │   ├── images/                 # Popup/overlay images + welcome-screen logo, referenced from details/*.json
    │   ├── targets/                # Raw source photos to be compiled into targets.mind
    │   ├── targets.mind            # Compiled MindAR image target file
    │   └── welcome.json            # Welcome-screen text (title, subtitle, body, credits, logo)
    ├── royal/
    ├── cmb/
    └── poster/
        └── ...                      # Same shape as act_so/
```

**Index alignment:** `app.py` sorts `details/*.json` alphabetically to assign target index 0, 1, 2... and `build_targets.js` sorts `targets/*.jpg` alphabetically to assign the same indices when compiling `targets.mind`. These two folders must contain the same number of files, named so their alphabetical order lines up 1:1, or a target's popup will show the wrong content. `images/` is separate and doesn't need to match — it just holds whatever pictures `details/*.json` references via their `image` field, which should point at `/content/images/<file>`.

## Target detail JSON format

Each file in `content/<pack>/details/<id>.json` should look like:

```json
{
  "name": "Large Aperture Telescope",
  "description": "A description of the target, shown in the popup.",
  "image": "/content/images/lat.jpg",
  "caption": "Optional image caption."
}
```

- `image` and `caption` are optional — leave `image` empty (`""`) to hide the image/caption area entirely.
- There's no `height` field to set by hand: `app.py` computes each target's aspect ratio automatically from its real photo in `targets/` at startup, so the AR tracking plane always matches the actual target image's proportions. If a pack has no `targets/` folder yet, it falls back to `1.0`.

## Welcome-screen content

Each content pack can include a `welcome.json` controlling the welcome modal shown before the camera starts:

```json
{
  "browser_title": "Simons Observatory AR App",
  "title": "Simons Observatory",
  "subtitle": "Royal Society Summer Science Exhibition",
  "body": "Welcome! Point your device's camera at any of the objects in the image to unlock target descriptions in real time.",
  "credits": "Talen Sun, Mathew Madhavacheril, and Josh Borrow",
  "logo": "/content/images/logos.jpg",
  "logo_alt": "Logos of all the organizations involved in SO"
}
```

If a pack doesn't have a `welcome.json`, sensible generic defaults are used instead -- a missing file never crashes the app. Leave `logo`/`logo_alt` empty to omit the logo image entirely (useful for packs, like `cmb`, that don't have one).

## Building/rebuilding a content pack's targets.mind

Whenever you add, remove, or rename files in a content pack's `targets/` folder, recompile:

```bash
node build_targets.js content/act_so
# or: AR_PATH=content/act_so node build_targets.js
```

If a target isn't detecting or tracking reliably, it's almost always about the source photo itself rather than the code -- MindAR needs sharp, high-contrast, non-repeating visual detail spread across the whole image to lock onto. Large flat/blank regions, repeating patterns (grids, uniform speckle/noise), and low-contrast images all track poorly regardless of how the rest of the app is configured. [MindAR's online compiler tool](https://hiukim.github.io/mind-ar-js-doc/tools/compile) is useful for previewing exactly which feature points get extracted from a candidate image before committing to a physical printout.

## Running locally

**Requirements:** Python 3.9+, `fastapi`, `uvicorn`, `jinja2`, `Pillow`.

```bash
pip install fastapi uvicorn jinja2 Pillow
AR_PATH=content/act_so PORT=8000 python app.py
```

`AR_PATH` is required -- the app will refuse to start without it, rather than guessing which content pack to serve. Open the server on a phone (or a desktop with a webcam) over HTTPS -- most mobile browsers require a secure context to grant camera permission, so for real-device testing you'll likely need to deploy behind HTTPS or use a tunneling tool (e.g. ngrok) during development.

### Running multiple exhibits at once

Since exhibit data is fully external to the code, start one process per exhibit with a different `AR_PATH` and `PORT`:

```bash
AR_PATH=content/act_so PORT=8001 python app.py &
AR_PATH=content/royal  PORT=8002 python app.py &
AR_PATH=content/cmb    PORT=8003 python app.py &
AR_PATH=content/poster PORT=8004 python app.py &
```

## Running with Docker

The Docker image contains source code only -- content packs are **not** baked in. Mount the content pack you want to serve to `/content` at runtime:

```bash
docker build -t ar-viewer .
docker run -d -p 8001:8000 -v $(pwd)/content/act_so:/content ar-viewer
docker run -d -p 8002:8000 -v $(pwd)/content/royal:/content ar-viewer
docker run -d -p 8003:8000 -v $(pwd)/content/cmb:/content ar-viewer
docker run -d -p 8004:8000 -v $(pwd)/content/poster:/content ar-viewer
```

Each container serves whichever pack is mounted at `/content`, on its own port -- run as many at once as you have exhibits.
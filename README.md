# AR Viewer

A web-based augmented reality experience built for astrophysics public outreach. Point a phone or tablet camera at a printed image of the Simons Observatory site (or your desired target map), and the app overlays labels and information about each target object.

Built with [A-Frame](https://aframe.io/) and [MindAR](https://hiukim.github.io/mind-ar-js-doc/) for image tracking, with a small [FastAPI](https://fastapi.tiangolo.com/) backend serving target metadata.

**Developed by:** Talen Sun, Mathew Madhavacheril, and Josh Borrow

---

## How it works

1. The user opens the page in a mobile browser and grants camera access.
2. `index.html` renders an A-Frame scene using the `mindar-image` component, which tracks a compiled image target file (`static/act_so.mind`) against the live camera feed.
3. Each trackable region of the source image is represented by an `<a-entity>` with a `mindar-image-target` index. The entity's `data-*` attributes (title, description, image, caption) are filled in server-side by Jinja from `app_memory`.
4. `ar_system.js` listens for `targetFound` / `targetLost` events on each entity and shows/hides a popup card with the target's name, description, and optional image + caption.
5. `app.py` (FastAPI) loads a lookup table (`targets_config_act_so.json`) mapping numeric target indices to string IDs, then loads the full detail JSON for each ID from `details_act_so/` into memory at startup. It serves `index.html` at `/` and exposes target details as JSON at `/details_act_so/{target_id}`.

## Project structure

```
.
├── app.py                          # FastAPI app: serves index.html and the details API
├── index.html                      # AR scene, welcome modal, popup UI (Jinja template)
├── ar_system.js                    # Client-side logic for popup show/hide + image loading
├── targets_config_act_so.json      # Maps target index -> target string ID
├── request_logging_db.py           # Optional request logging
├── static/
│   ├── act_so.mind                 # Compiled MindAR image target file
│   └── ar_system.js                # Served copy of the client script
├── images_act_so/                  # Images referenced by the UI (logos, popup images)
└── details_act_so/
    └── <target_id>.json            # One file per target: name, description, image, caption, height
```

## Target detail JSON format

Each file in `details_act_so/<id>.json` should look like:

```json
{
  "name": "Large Aperture Telescope",
  "description": "A description of the target, shown in the popup.",
  "image": "/images_act_so/lat.jpg",
  "caption": "Optional image caption.",
  "height": 1.2
}
```

- `image` and `caption` are optional — leave `image` empty (`""`) to hide the image/caption area entirely.
- `height` controls the size of the tracking plane placed over the target in the AR scene.

## Running locally

**Requirements:** Python 3.9+, `fastapi`, `uvicorn`, `jinja2`.

```bash
pip install fastapi uvicorn jinja2
python app.py
```

The server starts on `http://0.0.0.0:8000`. Open it on a phone (or a desktop with a webcam) over HTTPS — most mobile browsers require a secure context to grant camera permission, so for real-device testing you'll likely need to deploy behind HTTPS or use a tunneling tool (e.g. ngrok) during development.

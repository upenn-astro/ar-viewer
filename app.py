# HTTPException is the tool used to get web errors instead of server errors.
# BackgroundTasks: Allows functions (like logging) to run asynchronously after a response is sent so the user doesn't experience lag.
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks  
from fastapi.templating import Jinja2Templates # Plugins that tells Python how to read an HTML file and send it to the browser
from fastapi.staticfiles import StaticFiles
import json
import os
import subprocess
from uuid import uuid4
from PIL import Image # Pillow library for image processing, used to calculate aspect ratios of target images

from request_logging_db import init_db, is_logging_disabled, log_root_request

AR_PATH_ENV_VAR = "AR_PATH"

AR_PATH = os.environ.get(AR_PATH_ENV_VAR, "").strip()

if not AR_PATH:
    raise RuntimeError(
        f"{AR_PATH_ENV_VAR} environment variable is not set. "
        f"Set it to a content pack folder, e.g.:\n"
        f"    AR_PATH=content/act_so python app.py"
    )

# Converts a relative folder path (like content/act_so) into a absolute path starting from system root 
# (e.g., /Users/name/app/content/act_so)
AR_PATH = os.path.abspath(AR_PATH)

print(f"Using content pack: {AR_PATH}")

def build_mind_targets():
    """
    Starts the Node.js compiler on startup if targets.mind does not exist.
    """
    targets_dir = os.path.join(AR_PATH, "targets")
    mind_file = os.path.join(AR_PATH, "targets.mind")

    if not os.path.exists(targets_dir):
        print(f"No targets directory found at {targets_dir}, skipping compilation.")
        return

    if os.path.exists(mind_file):
        print(f"Found compiled {mind_file}, skipping compilation.")
        return

    print(f"Auto-compiling MindAR targets for '{AR_PATH}'...")
    try:
        result = subprocess.run(
            ["node", "build_targets.js", AR_PATH],
            capture_output=True,
            text=True,
            check=True
        )
        print(result.stdout)
    except FileNotFoundError:
        print("Warning: 'node' binary not found in environment. Skipping auto-compilation.")
    except subprocess.CalledProcessError as e:
        print(f"Target compilation failed with error code {e.returncode}:")
        print(e.stderr)

# Run target compilation before reading details
build_mind_targets()

# Name the app to make the /docs dashboard look professional
app = FastAPI(title="AR Target Details API")


@app.on_event("startup")
async def startup_event():
    if not is_logging_disabled():
        init_db()

# Tells FastAPI where to find JS file
app.mount("/static", StaticFiles(directory="static"), name="static")

# Tells FastAPI to find the content pack folder, which contains details, targets, and targets.mind files
app.mount("/content", StaticFiles(directory=AR_PATH), name="content")


# Tells Jinja to look in the current folder for index.html; and initializes Jinja
templates = Jinja2Templates(directory=".")


def get_request_ip(request: Request) -> str:
    """Resolve client IP, preferring trusted reverse-proxy forwarding headers."""
    x_forwarded_for = request.headers.get("x-forwarded-for", "").strip()
    if x_forwarded_for:
        # RFC 7239 style proxy chains use comma-separated client/proxy IPs.
        forwarded_ip = x_forwarded_for.split(",", 1)[0].strip()
        if forwarded_ip:
            return forwarded_ip

    x_real_ip = request.headers.get("x-real-ip", "").strip()
    if x_real_ip:
        return x_real_ip

    forwarded = request.headers.get("forwarded", "")
    if forwarded:
        parts = [part.strip() for part in forwarded.split(";")]
        for part in parts:
            if part.lower().startswith("for="):
                return part.split("=", 1)[1].strip('"[]')

    return request.client.host if request.client else ""


def load_all_target_details(
    details_dir=os.path.join(AR_PATH, "details"),
    targets_dir=os.path.join(AR_PATH, "targets")
):
    """
    Reads all JSON files into memory on startup from the details directory in
    alphabetical order, mapping each to target indices 0, 1, 2... to guarantee 
    exact alignment with the Node target builder. Also calculates each target image's
    aspect ratio (height/width) so A-Frame planes auto-scale perfectly.
    """
    master_database = {} # Initializes an empty dictionary that will store target details indexed by number (0, 1, 2...).

    # Check if the details directory exists; if not, print an error and return an empty database
    if not os.path.exists(details_dir):
        print(f"Error: Directory '{details_dir}' does not exist.")
        return master_database

    # Sort JSON files alphabetically to guarantee index alignment with Node.js
    json_files = sorted([f for f in os.listdir(details_dir) if f.endswith(".json")])

    # target_files will store the list of target files in the targets directory, sorted alphabetically.
    target_files = []
    if os.path.exists(targets_dir):
        target_files = sorted([
            f for f in os.listdir(targets_dir) 
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
        ])

    print(f"Loading target details from '{details_dir}' (Alphabetical Order):")
    for index, file_name in enumerate(json_files):
        filepath = os.path.join(details_dir, file_name)
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                data = json.load(file)

            if index < len(target_files): # Checks if a target image exists at the corresponding index position
                img_path = os.path.join(targets_dir, target_files[index]) # Constructs the path to the target image
                # Auto-calculate aspect ratio if corresponding target image exists
                try:
                    with Image.open(img_path) as img:
                        w, h = img.size
                        aspect_ratio = round(h / w, 4)
                        data["height"] = aspect_ratio
                        print(f"   [Target Index {index}] <- {file_name} | {target_files[index]} ({w}x{h}) -> height ratio: {aspect_ratio}")
                except Exception as img_err:
                    print(f"   [Target Index {index}] <- {file_name} (Failed to read targetimage '{target_files[index]}': {img_err})")
                    data.setdefault("height", 1.0)
            else:
                data.setdefault("height", 1.0)
                print(f"   [Target Index {index}] <- {file_name} (No matching target image file found)")

            master_database[index] = data

        except Exception as e:
            print(f"Skipping {file_name}: {e}")

    return master_database

app_memory = load_all_target_details() # Stores all details in app_memory as a dictionary

def load_welcome_content():
    """
    Reads welcome.json from the active content pack. Falls back to
    default if the pack doesn't have one.
    """
    defaults = {
        "browser_title": "Simons Observatory AR App",
        "title": "Simons Observatory",
        "subtitle": "",
        "body": "Welcome! Point your device's camera at any of the objects in the image to unlock target descriptions in real time.",
        "credits": "Talen Sun, Mathew Madhavacheril, and Josh Borrow",
        "logo": "/content/images/logos.jpg",
        "logo_alt": "Logos of all the organizations involved in SO"
    }
    
    filepath = os.path.join(AR_PATH, "welcome.json") # Looks for a custom welcome.json file in the active content pack folder.
    if not os.path.exists(filepath):
        print(f"No welcome.json found in '{AR_PATH}', using default welcome content.")
        return defaults
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            return {**defaults, **json.load(file)}
    except Exception as e:
        print(f"Error reading welcome.json: {e}. Using default welcome content.")
        return defaults

welcome = load_welcome_content()


@app.head("/")
async def head_root(request: Request, background_tasks: BackgroundTasks):
    """Handle HEAD requests to the root path. For some reason FastAPI does not
    do this automatically. Required for SSL."""
    return {}

# Serve the HTML
@app.get("/") # Acts as a listener for the root URL (/)
async def home(request: Request, background_tasks: BackgroundTasks):
    """Jinja processes index.html and sends it to the browser."""
    if not is_logging_disabled():
        user_agent = request.headers.get("user-agent", "")
        ip_address = get_request_ip(request)
        request_id = request.headers.get("x-request-id", str(uuid4()))
        accept_language = request.headers.get("accept-language", "")
        background_tasks.add_task(
            log_root_request,
            user_agent,
            ip_address,
            request_id,
            accept_language,
            request.method,
            request.url.path,
        )
    # Using explicit keywords (request=, name=, context=) prevents the crash!
    return templates.TemplateResponse(
        request=request, 
        name="index.html", # Tells Jinja which template file to open from the current directory
        context={"app_memory": app_memory, "welcome": welcome} # Takes app_memory and the welcome content and passes it to the template
    )

# 2: Serve the Data API ---
@app.get("/details/{target_id}") # When a request is made to /details/{target_id}, this function is called
def get_details(target_id: int):
    """JavaScript fetches JSON from here."""
    if target_id not in app_memory: # Checks if the ID exists in the app_memory, and sends a 404 error if it doesn't
        raise HTTPException(status_code=404, detail=f"Details with ID {target_id} not found.")
    return app_memory[target_id] # If the ID exists, return the corresponding details

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", "8001"))
    uvicorn.run(app, host="0.0.0.0", port=port)
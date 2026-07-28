from fastapi import FastAPI, Request, HTTPException, BackgroundTasks # HTTPException is the tool used to get web errors instead of server errors
from fastapi.templating import Jinja2Templates # Plugins that tells Python how to read an HTML file and send it to the browser
from fastapi.staticfiles import StaticFiles
import json
import os
from uuid import uuid4

from request_logging_db import init_db, is_logging_disabled, log_root_request

AR_PATH_ENV_VAR = "AR_PATH"

AR_PATH = os.environ.get(AR_PATH_ENV_VAR, "").strip()

if not AR_PATH:
    raise RuntimeError(
        f"{AR_PATH_ENV_VAR} environment variable is not set. "
        f"Set it to a content pack folder, e.g.:\n"
        f"    AR_PATH=content/act_so python app.py"
    )

AR_PATH = os.path.abspath(AR_PATH)

print(f"Using content pack: {AR_PATH}")

# Name the app to make the /docs dashboard look professional
app = FastAPI(title="AR Target Details API")


@app.on_event("startup")
async def startup_event():
    if not is_logging_disabled():
        init_db()

# Tells FastAPI where to find JS file
app.mount("/static", StaticFiles(directory="static"), name="static")

# Tells FastAPI to find the content pack folder, which contains the details, images, and targets.mind files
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


def load_all_target_details(directory_name=os.path.join(AR_PATH, "details")):
    """
    Reads all JSON files into memory on startup from the details directory in
    alphabetical order, mapping each to target indices 0, 1, 2... to guarantee 
    exact alignment with the Node target builder.
    """
    master_database = {}

    if not os.path.exists(directory_name):
        print(f"Error: Directory '{directory_name}' does not exist.")
        return master_database

    # Sort JSON files alphabetically to guarantee index alignment with Node.js
    json_files = sorted([f for f in os.listdir(directory_name) if f.endswith(".json")])

    print(f"Loading target details from '{directory_name}' (Alphabetical Order):")
    for index, file_name in enumerate(json_files):
        filepath = os.path.join(directory_name, file_name)
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                master_database[index] = json.load(file)
                print(f"   [Target Index {index}] <- {file_name}")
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
    
    filepath = os.path.join(AR_PATH, "welcome.json")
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

# 1: Serve the HTML ---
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
        context={"app_memory": app_memory, "welcome": welcome} # Takes app_memory and welcome content and passes it to the template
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
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
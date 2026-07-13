from fastapi import FastAPI, Request, HTTPException, BackgroundTasks # HTTPException is the tool used to get web errors instead of server errors
from fastapi.templating import Jinja2Templates # Plugins that tells Python how to read an HTML file and send it to the browser
from fastapi.staticfiles import StaticFiles
import json
import os
from uuid import uuid4

from request_logging_db import init_db, is_logging_disabled, log_root_request


# Name the app to make the /docs dashboard look professional
app = FastAPI(title="AR Target Details API")


@app.on_event("startup")
async def startup_event():
    if not is_logging_disabled():
        init_db()

# Tells FastAPI where to find  JS and .mind files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Tells FastAPI to map your image folder to the URL web path
app.mount("/images_act_so", StaticFiles(directory="images_act_so"), name="images_act_so")

# Tells Jinja to look in the current folder for index.html; and initilizes Jinja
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

def load_id_table():
    """Loads the ID table from the targets_config json file."""
    try:
        with open("targets_config_act_so.json", "r") as file:
            raw_config = json.load(file)
            # Convert the keys to integers
            return {int(key): value for key, value in raw_config.items()}
    except Exception as e:
        print(f"Error loading ID table: {e}")
        return {}


def load_all_target_details(directory_name="details_act_so"):
    """Reads all JSON files into memory on startup from the details directory."""
    master_database = {}
    id_table = load_id_table()

    if not id_table:
        print("Error: ID table is empty.")
        return master_database

    for index, file_id in id_table.items():
        filepath = os.path.join(directory_name, f"{file_id}.json") # Creates the file path using os
        try: # Attempt the next lines, but not to crash the entire server if they fail
            with open(filepath, 'r') as file:
                master_database[index] = json.load(file)
        except Exception as e: # If the try block fails, print a warning message
            print(f"Skipping {file_id}: {e}")

    return master_database

app_memory = load_all_target_details() # Stores all details in app_memory as a dictionary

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
        context={"app_memory": app_memory} # Takes app_memory and passes it to the template
    )

# 2: Serve the Data API ---
@app.get("/details_act_so/{target_id}") # When a request is made to /details/{target_id}, this function is called
def get_details(target_id: int):
    """JavaScript fetches JSON from here."""
    if target_id not in app_memory: # Checks if the ID exists in the app_memory, and sends a 404 error if it doesn't
        raise HTTPException(status_code=404, detail=f"Details with ID {target_id} not found.")
    return app_memory[target_id] # If the ID exists, return the corresponding details

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
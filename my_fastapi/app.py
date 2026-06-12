from fastapi import FastAPI, Request, HTTPException # HTTPException is the tool used to get web errors instead of server errors
from fastapi.templating import Jinja2Templates # Plugins that tells Python how to read an HTML file and send it to the browser
from fastapi.staticfiles import StaticFiles
import json
import os


# Name the app to make the /docs dashboard look professional
app = FastAPI(title="AR Target Details API")

# Tells FastAPI where to find  JS and .mind files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Tells Jinja to look in the current folder for index.html; and initilizes Jinja
templates = Jinja2Templates(directory=".")

id_table = {
    0: "Orion_Nebula",
    1: "Rosette_Nebula",
    2: "Milky_Way",
    3: "NGC4261",
    4: "CAC",
    5: "IRAS07024",
    6: "NGC2170",
    7: "NGC2174",
    8: "LBN867"
}

def load_all_target_details(directory_name="details"):
    """Reads all JSON files into memory on startup from the details directory."""
    master_database = {}
    for index, file_id in id_table.items():
        filepath = os.path.join(directory_name, f"{file_id}.json") # Creates the file path using os
        try: # Attempt the next lines, but not to crash the entire server if they fail
            with open(filepath, 'r') as file:
                master_database[index] = json.load(file)
        except Exception as e: # If the try block fails, print a warning message
            print(f"Skipping {file_id}: {e}")

    return master_database

app_memory = load_all_target_details() # Stores all details in app_memory as a dictionary

# --- ROUTE 1: Serve the HTML ---
@app.get("/") # Acts as a listener for the root URL (/)
def home(request: Request):
    """Jinja processes index.html and sends it to the browser."""
    # Using explicit keywords (request=, name=, context=) prevents the crash!
    return templates.TemplateResponse(
        request=request, 
        name="index.html", # Tells Jinja which template file to open from the current directory
        context={"app_memory": app_memory} # Takes app_memory and passes it to the template
    )

# --- ROUTE 2: Serve the Data API ---
@app.get("/details/{target_id}") # When a request is made to /details/{target_id}, this function is called
def get_details(target_id: int):
    """JavaScript fetches JSON from here."""
    if target_id not in app_memory: # Checks if the ID exists in the app_memory, and sends a 404 error if it doesn't
        raise HTTPException(status_code=404, detail=f"Details with ID {target_id} not found.")
    return app_memory[target_id] # If the ID exists, return the corresponding details

if __name__ == "__main__":
    import uvicorn
    # Changed to 8000 to avoid Mac port conflicts
    uvicorn.run(app, host="0.0.0.0", port=8000)
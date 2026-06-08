from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI()

# Tell FastAPI to serve your front-end assets (images, .mind files, etc.)
app.mount("/static", StaticFiles(directory="static"), name="static")

# When someone visits the root URL, hand them your main HTML file
@app.get("/")
async def serve_frontend():
    return FileResponse("static/index.html")
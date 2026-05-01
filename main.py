"""
main.py — FastAPI Application Entry Point

This is the root of the application. It:
- Creates the FastAPI app instance
- Registers all API routers (palette, fonts, export)
- Serves the single-page frontend (index.html) at the root path
- Configures CORS for local development flexibility

Design decision: We serve the frontend directly from FastAPI rather than
using a separate static file server. This keeps deployment simple — one
process, one port, zero coordination overhead. Think of it like a food
truck that also sells drinks — one stop, everything you need.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from routers import palette, fonts, export

# --- App Initialisation ---
app = FastAPI(
    title="Aesthetic Colour Palette & Font Pairing Generator",
    description="Generate beautiful colour palettes and font pairings for your design projects.",
    version="1.0.0",
)

# Allow cross-origin requests during local development.
# In production, replace "*" with your actual frontend domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Mount Static Files ---
# Serve files from the /static directory under the /static URL prefix.
# This is where index.html and any other frontend assets live.
app.mount("/static", StaticFiles(directory="static"), name="static")

# --- Register API Routers ---
# Each router handles a distinct domain of functionality.
# The /api prefix separates API routes from the frontend route.
app.include_router(palette.router, prefix="/api")
app.include_router(fonts.router, prefix="/api")
app.include_router(export.router, prefix="/api")


# --- Frontend Route ---
@app.get("/", include_in_schema=False)
async def serve_frontend():
    """
    Serve the single-page frontend application.
    Any unknown route returns the same index.html — important for
    client-side URL state (shareable links) to work correctly.
    """
    return FileResponse("static/index.html")


# --- Dev Server Entry Point ---
if __name__ == "__main__":
    # Run with hot-reload in development. In production, use:
    #   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

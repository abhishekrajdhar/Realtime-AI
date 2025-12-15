from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.websocket import router as ws_router
from app.api import router as api_router
import logging

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)

# CORS Configuration
# In production, specify exact origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Router Inclusion
from fastapi.staticfiles import StaticFiles
import os

# Router Inclusion
app.include_router(ws_router)
app.include_router(api_router)

# Mount Frontend removed from here

@app.on_event("startup")
async def startup_event():
    logger.info(f"Starting {settings.APP_NAME}...")
    # Optional: Check DB connection here if desired
    # Database.get_client() will initialize lazily or we can force it here.

@app.on_event("shutdown")
async def shutdown_event():
    logger.info(f"Shutting down {settings.APP_NAME}...")

@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "1.0.0"}

# Mount Frontend (Static Files) - Catch All MUST be last
if os.path.exists("frontend"):
    app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    # For local debugging
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

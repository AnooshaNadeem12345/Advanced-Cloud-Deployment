"""
Vercel serverless entrypoint for FastAPI application.

Vercel auto-detects FastAPI and expects a top-level `app` export.
This file imports the full FastAPI app from src.main with error handling.
"""

import sys
import os
import logging

# Configure logging before anything else
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Ensure the backend root is on the Python path so `src.main` resolves
_backend_root = os.path.abspath(os.path.dirname(__file__))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)

try:
    from src.main import app  # noqa: F401
    logger.info("Successfully imported src.main:app")
except Exception as e:
    logger.error(f"Failed to import src.main:app: {e}", exc_info=True)
    # Fallback: create a minimal app so the function doesn't crash
    from fastapi import FastAPI
    app = FastAPI()

    @app.get("/")
    async def root():
        return {"status": "error", "message": str(e)}

    @app.get("/health")
    async def health():
        return {"status": "degraded", "error": str(e)}

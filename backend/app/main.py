from pathlib import Path
from typing import Dict

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.app.routes import router

ROOT = Path(__file__).resolve().parents[2]

app = FastAPI(title="Gomoku API")
app.include_router(router)


@app.get("/api/health")
def health_check() -> Dict[str, str]:
    return {"status": "ok"}


# Static files must be mounted after all API routes
frontend_dir = ROOT / "frontend"
app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

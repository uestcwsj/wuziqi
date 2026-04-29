from pathlib import Path
from typing import Dict

from fastapi import FastAPI
from fastapi.responses import FileResponse

from backend.app.routes import router

ROOT = Path(__file__).resolve().parents[2]

app = FastAPI(title="Gomoku API")
app.include_router(router)

frontend_dir = ROOT / "frontend"


@app.get("/")
async def read_index():
    return FileResponse(str(frontend_dir / "index.html"))


@app.get("/styles.css")
async def read_css():
    return FileResponse(str(frontend_dir / "styles.css"))


@app.get("/app.js")
async def read_js():
    return FileResponse(str(frontend_dir / "app.js"))


@app.get("/api/health")
def health_check() -> Dict[str, str]:
    return {"status": "ok"}

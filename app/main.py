from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.config import get_base_url, get_settings


settings = get_settings()
BASE_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = BASE_DIR / "frontend"
ASSETS_DIR = FRONTEND_DIR / "assets"


app = FastAPI(
    title=settings.project_name,
    version="0.1.0",
    description="Data platform local API with integrated static frontend.",
    servers=[
        {"url": get_base_url(), "description": "Project host"},
        {"url": f"http://localhost:{settings.project_port}", "description": "Localhost"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")


@app.get("/", include_in_schema=False)
def read_frontend_index() -> FileResponse:
    index_file = FRONTEND_DIR / "index.html"
    return FileResponse(index_file)

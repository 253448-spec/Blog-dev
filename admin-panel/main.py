from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="InkStack CMS Admin Panel", version="1.0.0")

HTML_PATH = Path(__file__).parent / "admin.html"


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "admin-panel"}


@app.get("/", response_class=HTMLResponse)
def serve_admin() -> HTMLResponse:
    return HTMLResponse(content=HTML_PATH.read_text(encoding="utf-8"))

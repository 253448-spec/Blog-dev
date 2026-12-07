import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="InkStack CMS Admin Panel", version="1.0.0")

HTML_PATH = Path(__file__).parent / "admin.html"
CMS_URL = os.getenv("CMS_URL", "http://127.0.0.1:8080").rstrip("/")
BLOG_URL = os.getenv("BLOG_URL", "http://127.0.0.1:8082").rstrip("/")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "admin-panel"}


@app.get("/", response_class=HTMLResponse)
def serve_admin() -> HTMLResponse:
    content = HTML_PATH.read_text(encoding="utf-8")
    content = (
        content.replace("http://127.0.0.1:8080/api/v1", f"{CMS_URL}/api/v1")
        .replace('href="http://127.0.0.1:8082/"', f'href="{BLOG_URL}/"')
        .replace("http://127.0.0.1:8082", BLOG_URL)
    )
    return HTMLResponse(content=content)

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from app import client
from app.config import settings
from app.templates import render_home_page, render_post_page

app = FastAPI(title=settings.app_name, version="1.1.0")


class SubscribeRequest(BaseModel):
    email: str


@app.post("/api/subscribe")
async def subscribe_proxy(payload: SubscribeRequest) -> JSONResponse:
    code, message = await client.subscribe_email(payload.email)
    return JSONResponse(status_code=code, content={"message": message})


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "blog-dev"}


@app.get("/", response_class=HTMLResponse)
async def home() -> HTMLResponse:
    posts, error = await client.fetch_published_posts()
    profile = await client.fetch_site_profile()
    return HTMLResponse(content=render_home_page(posts, error=error, profile=profile))


@app.get("/posts/{slug}", response_class=HTMLResponse)
async def post_detail(slug: str) -> HTMLResponse:
    all_posts, _ = await client.fetch_published_posts()
    post = next((item for item in all_posts if item.get("slug") == slug), None)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artículo '{slug}' no encontrado o no publicado.",
        )

    compiled_html = await client.fetch_compiled_html(post.get("build_id"))
    metrics = await client.fetch_post_metrics(post["document_id"])
    profile = await client.fetch_site_profile()
    return HTMLResponse(
        content=render_post_page(
            post, compiled_html, metrics, all_posts=all_posts, is_preview=False, profile=profile
        )
    )


@app.get("/preview/{slug}", response_class=HTMLResponse)
async def post_preview(slug: str) -> HTMLResponse:
    doc = await client.fetch_any_document_by_slug(slug)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Documento '{slug}' no existe en el CMS.",
        )

    all_posts, _ = await client.fetch_published_posts()
    profile = await client.fetch_site_profile()
    return HTMLResponse(
        content=render_post_page(
            doc, None, None, all_posts=all_posts, is_preview=True, profile=profile
        )
    )

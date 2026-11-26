from typing import Any, Optional

import httpx

from app.config import settings


async def fetch_published_posts() -> tuple[list[dict[str, Any]], Optional[str]]:
    """Obtiene únicamente los documentos PUBLICADO desde el CMS (puerto 8080)."""
    url = f"{settings.cms_url}/api/v1/documents"
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_sec) as client:
            resp = await client.get(url, params={"status": "PUBLICADO"})
            resp.raise_for_status()
            return resp.json(), None
    except httpx.HTTPError as exc:
        return [], f"No se pudo conectar con el CMS ({settings.cms_url}): {exc}"


async def fetch_all_documents() -> tuple[list[dict[str, Any]], Optional[str]]:
    """Obtiene todos los documentos sin filtrar estado (para /preview/{slug})."""
    url = f"{settings.cms_url}/api/v1/documents"
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_sec) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            return resp.json(), None
    except httpx.HTTPError as exc:
        return [], f"No se pudo conectar con el CMS ({settings.cms_url}): {exc}"


async def fetch_post_by_slug(slug: str) -> Optional[dict[str, Any]]:
    posts, _ = await fetch_published_posts()
    return next((post for post in posts if post.get("slug") == slug), None)


async def fetch_any_document_by_slug(slug: str) -> Optional[dict[str, Any]]:
    docs, _ = await fetch_all_documents()
    return next((doc for doc in docs if doc.get("slug") == slug), None)


async def fetch_compiled_html(build_id: Optional[str]) -> Optional[str]:
    """Si existe build_id, intenta obtener el HTML compilado desde static-sites-generator (8001)."""
    if not build_id:
        return None
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_sec) as client:
            build_resp = await client.get(f"{settings.generator_url}/api/v1/builds/{build_id}")
            if build_resp.status_code != 200:
                return None
            page_id = build_resp.json().get("page_id")
            if not page_id:
                return None
            html_resp = await client.get(
                f"{settings.generator_url}/api/v1/pages/{page_id}/content"
            )
            if html_resp.status_code == 200:
                return html_resp.text
    except httpx.HTTPError:
        return None
    return None


async def fetch_post_metrics(document_id: str) -> Optional[dict[str, Any]]:
    """Obtiene métricas reales a través del pasamanos del CMS (8080 -> 8000)."""
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_sec) as client:
            resp = await client.get(
                f"{settings.cms_url}/api/v1/documents/{document_id}/metrics"
            )
            if resp.status_code == 200:
                return resp.json()
    except httpx.HTTPError:
        return None
    return None


async def fetch_site_profile() -> dict[str, Any]:
    """Obtiene el perfil del autor y textos del Hero desde el CMS (8080)."""
    default_profile = {
        "blog_name": "InkStack Engineering",
        "hero_title": "Ingeniería de software, arquitectura limpia y sistemas reales.",
        "hero_subtitle": "Ensayos técnicos, patrones de diseño en Python y decisiones de arquitectura explicadas desde el código hasta producción.",
        "author_name": "Salazar Gumeta",
        "author_role": "Senior Backend Architect",
        "avatar_initials": "SG",
        "bio": "Diseño plataformas distribuidas, APIs de alto rendimiento en Python y arquitecturas desacopladas listas para producción.",
        "badges": ["Python 3.12", "FastAPI", "Hexagonal", "Distributed Systems"],
    }
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_sec) as client:
            resp = await client.get(f"{settings.cms_url}/api/v1/profile")
            if resp.status_code == 200:
                return resp.json()
    except httpx.HTTPError:
        pass
    return default_profile


async def subscribe_email(email: str) -> tuple[int, str]:
    """Envía el correo de suscripción al CMS (8080) y retorna (status_code, mensaje)."""
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_sec) as client:
            resp = await client.post(
                f"{settings.cms_url}/api/v1/subscribers",
                json={"email": email},
            )
            if resp.status_code == 201:
                return 201, "¡Suscripción confirmada!"
            data = resp.json()
            return resp.status_code, str(data.get("detail", "No se pudo suscribir."))
    except httpx.HTTPError as exc:
        return 502, f"Error conectando con el servidor: {exc}"

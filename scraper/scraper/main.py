"""FastAPI application for the MusicGard scraper service."""

from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Query, Request, status
from fastapi.staticfiles import StaticFiles

from scraper.base import BaseScraper, Provider
from scraper.providers import find_provider, load_providers, load_scraper

LOGOS_DIR = Path(__file__).with_name("logos")

app = FastAPI(title="MusicGard Scraper")
app.mount("/static/logos", StaticFiles(directory=LOGOS_DIR), name="logos")


def _logo_url(request: Request, provider: Provider) -> str:
    return str(request.base_url).rstrip("/") + provider.logo


def _require_provider(name: str) -> Provider:
    provider = find_provider(name)
    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown provider: {name}",
        )
    return provider


def _require_scraper(provider: Provider) -> BaseScraper:
    try:
        return load_scraper(provider)
    except (ImportError, LookupError) as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc


@app.get("/health/live")
async def liveness() -> dict[str, str]:
    """Report whether the scraper process is responding."""
    return {"status": "ok"}


@app.get("/providers")
def providers(request: Request) -> list[dict[str, str]]:
    """List provider metadata with absolute, locally hosted logo URLs."""
    return [
        {
            "name": provider.name,
            "module": provider.module,
            "site_url": provider.site_url,
            "logo": _logo_url(request, provider),
        }
        for provider in load_providers()
    ]


@app.get("/providers/{name}/health")
def provider_health(name: str) -> dict[str, object]:
    """Check whether the provider website is reachable."""
    provider = _require_provider(name)
    scraper = _require_scraper(provider)
    health = scraper.check_health()
    return {
        "provider": provider.name,
        "reachable": health.reachable,
        "status_code": health.status_code,
        "detail": health.detail,
    }


@app.get("/providers/{name}/search")
def provider_search(name: str, q: str = Query(min_length=1), limit: int = Query(20, ge=1, le=100)) -> list[dict[str, object]]:
    """Search a provider for tracks."""
    provider = _require_provider(name)
    scraper = _require_scraper(provider)
    try:
        tracks = scraper.search(q, limit)
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not read the provider's pages",
        ) from exc
    return [
        {
            "title": track.title,
            "artist": track.artist,
            "source_url": track.source_url,
            "audio_url": track.audio_url,
            "cover_url": track.cover_url,
            "duration_seconds": track.duration_seconds,
        }
        for track in tracks
    ]

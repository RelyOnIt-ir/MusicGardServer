"""Abstract scraper interface shared by all music providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import httpx


@dataclass(frozen=True, slots=True)
class Provider:
    """Metadata for a single music provider."""

    name: str
    module: str
    site_url: str
    logo: str


@dataclass(frozen=True, slots=True)
class Track:
    """A track discovered on a provider, including its provider audio URL."""

    title: str
    source_url: str
    audio_url: str
    artist: str | None = None
    cover_url: str | None = None
    duration_seconds: int | None = None


@dataclass(frozen=True, slots=True)
class HealthStatus:
    """Result of checking whether a provider website is reachable."""

    reachable: bool
    status_code: int | None = None
    detail: str | None = None


class BaseScraper(ABC):
    """Interface every provider scraper must implement."""

    def __init__(self, provider: Provider) -> None:
        self.provider = provider

    @abstractmethod
    def search(self, query: str, limit: int = 20) -> list[Track]:
        """Search the provider and return matching tracks."""

    @abstractmethod
    def get_track(self, url: str) -> Track:
        """Load a single track, including its audio URL, from a provider page."""

    @abstractmethod
    def check_health(self) -> HealthStatus:
        """Report whether the provider website is reachable."""


class HttpBaseScraper(BaseScraper):
    """BaseScraper with a default provider website reachability check."""

    timeout: float = 10.0

    def check_health(self) -> HealthStatus:
        try:
            response = httpx.get(
                self.provider.site_url,
                timeout=self.timeout,
                follow_redirects=True,
                headers={"User-Agent": "MusicGardScraper/1.0"},
            )
        except httpx.HTTPError as exc:
            return HealthStatus(reachable=False, detail=str(exc))
        return HealthStatus(
            reachable=response.is_success,
            status_code=response.status_code,
        )

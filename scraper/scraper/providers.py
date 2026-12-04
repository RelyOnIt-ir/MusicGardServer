"""Load provider metadata and build scraper instances."""

import importlib
import json
from functools import lru_cache
from pathlib import Path
from typing import Iterator

from scraper.base import BaseScraper, Provider

PROVIDERS_FILE = Path(__file__).with_name("providers.json")


@lru_cache(maxsize=1)
def load_providers() -> tuple[Provider, ...]:
    """Read providers.json into Provider records."""
    data = json.loads(PROVIDERS_FILE.read_text(encoding="utf-8"))
    return tuple(Provider(**entry) for entry in data)


def slug(provider: Provider) -> str:
    """Return the URL-friendly identifier for a provider."""
    return provider.name.lower().replace(" ", "-")


def find_provider(name: str) -> Provider | None:
    """Match a provider by name or slug, case-insensitively."""
    wanted = name.lower()
    for provider in load_providers():
        if wanted in {provider.name.lower(), slug(provider)}:
            return provider
    return None


def load_scraper(provider: Provider) -> BaseScraper:
    """Import the provider's module and instantiate its ``Scraper`` class."""
    module = importlib.import_module(provider.module)
    scraper_class = getattr(module, "Scraper", None)
    if scraper_class is None:
        raise LookupError(f"{provider.module} does not define a Scraper class")
    return scraper_class(provider)


def iter_scrapers() -> Iterator[tuple[Provider, BaseScraper]]:
    """Yield every provider alongside its scraper instance."""
    for provider in load_providers():
        yield provider, load_scraper(provider)

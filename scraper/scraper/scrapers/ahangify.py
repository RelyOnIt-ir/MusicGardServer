"""Scraper implementation for the Ahangify provider."""

from scraper.base import HttpBaseScraper, Track


class AhangifyScraper(HttpBaseScraper):
    """Discover tracks and audio URLs on Ahangify."""

    def search(self, query: str, limit: int = 20) -> list[Track]:
        raise NotImplementedError("Ahangify search parsing is not implemented yet")

    def get_track(self, url: str) -> Track:
        raise NotImplementedError("Ahangify track parsing is not implemented yet")


Scraper = AhangifyScraper

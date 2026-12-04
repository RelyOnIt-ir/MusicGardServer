"""Scraper implementation for the Music-Fa provider."""

from scraper.base import HttpBaseScraper, Track


class MusicFaScraper(HttpBaseScraper):
    """Discover tracks and audio URLs on Music-Fa."""

    def search(self, query: str, limit: int = 20) -> list[Track]:
        raise NotImplementedError("Music-Fa search parsing is not implemented yet")

    def get_track(self, url: str) -> Track:
        raise NotImplementedError("Music-Fa track parsing is not implemented yet")


Scraper = MusicFaScraper

"""Scraper implementation for the Music-Del provider."""

from scraper.base import HttpBaseScraper, Track


class MusicDelScraper(HttpBaseScraper):
    """Discover tracks and audio URLs on Music-Del."""

    def search(self, query: str, limit: int = 20) -> list[Track]:
        raise NotImplementedError("Music-Del search parsing is not implemented yet")

    def get_track(self, url: str) -> Track:
        raise NotImplementedError("Music-Del track parsing is not implemented yet")


Scraper = MusicDelScraper

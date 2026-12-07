"""Discover Music-Fa posts and prefer the lowest advertised bitrate."""

import re
from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

from scraper.base import HttpBaseScraper, Track


class NoTrack(ValueError):
    """The post does not contain an importable track."""


ARTIST_STOPS = (" دانلود", " تکست", " به همراه", " با کیفیت", " با متن", " کامل", "(", ")", " + ")
ARTIST_JUNK = ("دانلود", "آهنگ", "ترند", "هوش مصنوعی")


def _clean_artist(name: str) -> str | None:
    for stop in ARTIST_STOPS:
        name = name.split(stop)[0]
    for junk in ARTIST_JUNK:
        name = name.replace(junk, "")
    name = re.sub(r"\s+", " ", name).strip(" .,،-")
    if not name or len(name) > 60 or len(name.split()) > 6:
        return None
    return name


def _meta_artist(soup: BeautifulSoup) -> str | None:
    description = soup.select_one('meta[name="description"][content]')
    if description is not None:
        for pattern in (r"با صدای\s+(.+)", r"\sاز\s+(.+?)\s+دانلود\s+آهنگ",
                        r"به نام\s+.+?\s+از\s+(.+)$"):
            match = re.search(pattern, description["content"])
            if match:
                name = _clean_artist(match[1])
                if name:
                    return name
    title = soup.select_one('meta[property="og:title"][content]')
    if title is not None:
        match = re.search(r"\sاز\s+([^A-Za-z]+)", title["content"])
        if match:
            return _clean_artist(match[1])
    return None


def post_url(url: str) -> str:
    parts = urlsplit(url)
    if (parts.scheme not in {"http", "https"} or parts.netloc != "musics-fa.com"
            or not re.fullmatch(r"/download-song/[0-9]+/?", parts.path)):
        raise ValueError("Expected a musics-fa.com/download-song/<id>/ URL")
    return "https://musics-fa.com" + parts.path.rstrip("/") + "/"


def parse_track(html: str, url: str) -> Track:
    soup = BeautifulSoup(html, "html.parser")
    article = soup.select_one("article.mf_pst:has(h1)")
    if article is None:
        raise NoTrack("Track post missing")

    song = (article.get("data-song") or "").strip()
    title = song or article.h1.get_text(" ", strip=True).removeprefix("دانلود آهنگ ").strip()
    if not title:
        raise NoTrack("Track title missing")
    artist = (article.get("data-artist") or "").strip() if song else None
    if not artist:
        artist = _meta_artist(soup)

    candidates = []
    for link in article.select("a.mf_mp3[href], .play[data-song], audio[src], audio source[src]"):
        label = f"{link.get('title', '')} {link.get_text(' ', strip=True)}"
        label = label.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
        audio = urljoin(url, link.get("href") or link.get("src") or link.get("data-song"))
        parts = urlsplit(audio)
        if parts.scheme in {"http", "https"} and parts.netloc and parts.path.lower().endswith(".mp3"):
            bitrate = re.search(r"(?<!\d)(32|48|64|96|128|160|192|224|256|320)(?!\d)", label)
            candidates.append((int(bitrate[0]) if bitrate else float("inf"), audio))
    if not candidates:
        raise NoTrack("No MP3 link on this post")
    _, audio = min(candidates, key=lambda candidate: candidate[0])
    image = soup.select_one('meta[property="og:image"][content]')
    cover = image["content"] if image else article.get("data-cover")
    return Track(title=title, artist=artist or None, source_url=url, audio_url=audio,
                 cover_url=urljoin(url, cover) if cover else None)


class MusicFaScraper(HttpBaseScraper):
    def _client(self) -> httpx.Client:
        return httpx.Client(timeout=self.timeout, headers={"User-Agent": "MusicGardScraper/1.0"})

    def _read(self, client: httpx.Client, url: str) -> Track:
        response = client.get(url)
        response.raise_for_status()
        return parse_track(response.text, url)

    def get_track(self, url: str) -> Track:
        with self._client() as client:
            return self._read(client, post_url(url))

    def search(self, query: str, limit: int = 20) -> list[Track]:
        with self._client() as client:
            response = client.get(
                self.provider.site_url, params={"s": query} if query else {}, follow_redirects=True
            )
            response.raise_for_status()
            listing = BeautifulSoup(response.text, "html.parser")
            tracks = []
            seen = set()
            for link in listing.select("article.mf_pst h2 a[href]"):
                try:
                    url = post_url(urljoin(self.provider.site_url, link["href"]))
                except ValueError:
                    continue
                if url in seen:
                    continue
                seen.add(url)
                try:
                    tracks.append(self._read(client, url))
                except NoTrack:
                    continue
                except httpx.HTTPStatusError as exc:
                    if exc.response.status_code in {404, 410}:
                        continue
                    raise
                if len(tracks) >= limit:
                    break
            return tracks


Scraper = MusicFaScraper

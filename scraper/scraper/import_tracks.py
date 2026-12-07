"""Import Music-Fa tracks through the main catalog API."""

import argparse
import os

import httpx

from scraper.base import Track
from scraper.providers import load_providers, load_scraper, slug


def publish(client: httpx.Client, provider: str, track: Track) -> str:
    response = client.post("tracks", json={
        "provider": provider, "title": track.title, "source_url": track.source_url,
        "audio_url": track.audio_url, "cover_url": track.cover_url,
        "duration_seconds": track.duration_seconds,
        "artist": track.artist,
    })
    if response.status_code == 409:
        return "conflict (skipped)"
    response.raise_for_status()
    return f"created track {response.json()['id']}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--url", help="Import one Music-Fa post")
    source.add_argument("--query", help="Search instead of reading the homepage")
    parser.add_argument("--limit", type=int, default=10, help="Maximum tracks from the listing")
    args = parser.parse_args()
    if not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")
    key = os.environ.get("MUSICGARD_API_KEY")
    if not key:
        parser.error("Set MUSICGARD_API_KEY to the main server's write key")
    provider, = load_providers()
    scraper = load_scraper(provider)
    try:
        tracks = ([scraper.get_track(args.url)] if args.url
                  else scraper.search(args.query or "", args.limit))
        with httpx.Client(base_url=os.getenv("MUSICGARD_API_URL", "http://127.0.0.1:8000"),
                          headers={"X-API-Key": key}, timeout=10) as catalog:
            for track in tracks:
                print(f"{track.source_url}: {publish(catalog, slug(provider), track)}")
        if not tracks:
            print("No tracks with an MP3 link found.")
    except (ValueError, httpx.HTTPError) as exc:
        parser.exit(1, f"Import failed: {exc}\n")


if __name__ == "__main__":
    main()

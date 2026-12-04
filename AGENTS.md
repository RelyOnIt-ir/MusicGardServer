# Repository Guidelines

## Service Architecture

MusicGardServer is a Python backend built around FastAPI and PostgreSQL. Its planned API supports browsing and searching a music catalog, streaming tracks, managing user accounts, and sharing public playlists. Store track metadata and source URLs in PostgreSQL. The audio stays on public music providers such as Music-Fa, Music-Del, and Ahangify; playback uses the provider’s audio URL.

Prioritize two features: scraping provider pages to discover tracks and audio URLs, and checking whether each provider is reachable. A reachable provider can still have a broken track link, so distinguish provider health from individual stream availability.

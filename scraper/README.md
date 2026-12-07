# MusicGard Scraper

Separate web service that discovers tracks and audio URLs from Iranian music
providers and reports whether each provider website is reachable. It runs
independently of the main `musicgard` API and keeps its own dependencies in
`requirements.txt`.

## Architecture

The service is a thin FastAPI layer over a provider registry and the abstract
scraper interface:

```mermaid
flowchart TD
    client["HTTP client"] --> app["FastAPI app - scraper/main.py"]
    app --> registry["providers.py"]
    registry --> config[("providers.json")]
    registry --> loader["importlib: load module by name"]
    loader --> impl["Provider Scraper class"]
    impl --> base["BaseScraper / HttpBaseScraper"]
    app --> static["StaticFiles - /static/logos"]
    static --> logos[("logos/")]
```

`GET /providers` reads `providers.json` and returns each provider's `name`,
`module`, `site_url`, and an absolute `logo` URL served from `logos/`.
`GET /providers/{name}/health` and `GET /providers/{name}/search` resolve the
provider, import its module, and call the matching method on the scraper
instance.

Every provider scraper implements this abstract interface:

```python
class BaseScraper(ABC):
    def search(self, query: str, limit: int = 20) -> list[Track]: ...
    def get_track(self, url: str) -> Track: ...
    def check_health(self) -> HealthStatus: ...
```

`HttpBaseScraper` adds a default `check_health` that issues an HTTP request
against `site_url`. This does not check the availability of individual MP3s.

## Layout

- `scraper/providers.json` lists every supported provider with its `name`,
  `module` (the Python module that implements the scraper), `site_url`, and
  `logo` path.
- `scraper/base.py` defines the abstract `BaseScraper` class that every provider
  scraper implements, plus the shared `Track`, `Provider`, and `HealthStatus`
  types.
- `scraper/scrapers/` holds one module per provider. Each module exposes a
  `Scraper` class built on `BaseScraper`.
- `scraper/logos/` stores the provider logos locally; the service serves them
  from `/static/logos/`.

## Endpoints

- `GET /health/live` - process liveness, no provider or network access.
- `GET /providers` - provider metadata with absolute, locally hosted logo URLs.
- `GET /providers/{name}/health` - provider website reachability check.
- `GET /providers/{name}/search?q=...` - search a provider for tracks.

`{name}` accepts the provider `name` or its slug, for example `music-fa`.

## Running

```bash
cd scraper
./setup-development.sh setup   # create scraper/.venv and install requirements.txt
./setup-development.sh run     # start Uvicorn on http://127.0.0.1:8001
```

Then:

```bash
curl -fsS http://127.0.0.1:8001/providers
curl -fsS http://127.0.0.1:8001/providers/music-fa/health
```

## Import Music-Fa tracks

From `scraper/`, with the main API running and its `MUSICGARD_API_KEY` exported:

```bash
.venv/bin/python -m scraper.import_tracks --url https://musics-fa.com/download-song/34833/
.venv/bin/python -m scraper.import_tracks --query 'هوروش بند' --limit 5
.venv/bin/python -m scraper.import_tracks --limit 10
```

The last command reads the homepage. Homepage and search imports scan the first
listing page. The scraper prefers the lowest labeled bitrate (usually 128 kbps)
and accepts a 320 kbps or unlabeled MP3 when that is all the post offers. Each match is sent
to `POST /tracks` at `MUSICGARD_API_URL` (default `http://127.0.0.1:8000`).
Existing tracks are skipped on conflict. Search alone never writes to the catalog.
When a Music-Fa post identifies an artist, the importer sends that name to the
catalog API, which creates or reuses the artist record and links it to the track.
The post's own artist field is used when present; otherwise the artist is read
from the post description or Open Graph title.
Genre and category associations remain empty unless supplied through the API's
existing ID fields; Music-Fa scraping does not currently identify them.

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
against `site_url`, so provider reachability works before track parsing is
implemented.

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

## Adding a provider

1. Add an entry to `providers.json` describing the `name`, `module`,
   `site_url`, and `logo`.
2. Drop the logo in `logos/` and point `logo` at `/static/logos/<file>`.
3. Create the scraper module and subclass `BaseScraper` (or `HttpBaseScraper`),
   implementing `search`, `get_track`, and `check_health`.
4. Export the class as `Scraper` so the loader can find it.

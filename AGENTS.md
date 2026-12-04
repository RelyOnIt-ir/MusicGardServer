# Repository Guidelines

## Service Architecture

MusicGardServer is a Python backend built around FastAPI and PostgreSQL. Its planned API supports browsing and searching a music catalog, streaming tracks, managing user accounts, and sharing public playlists. Store track metadata and source URLs in PostgreSQL. The audio stays on public music providers such as Music-Fa, Music-Del, and Ahangify; playback uses the provider’s audio URL.

Prioritize two features: scraping provider pages to discover tracks and audio URLs, and checking whether each provider is reachable. A reachable provider can still have a broken track link, so distinguish provider health from individual stream availability.

## Local development

The main API lives in `main/` and the provider scraper in `scraper/`; each has
its own `requirements.txt` and `setup-development.sh`. With Bash and pyenv on
your PATH, start the main API from its project directory:

```bash
cd main
./setup-development.sh setup   # Install the pinned Python if needed and prepare .venv
./setup-development.sh run     # Start Uvicorn with automatic reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API. From another terminal,
run `curl -fsS http://127.0.0.1:8000/health/live`; expect `{"status":"ok"}`.
This checks the API process only and requires no PostgreSQL or provider connection.
Configure `DATABASE_URL` as described in README.md and use `/health` to verify PostgreSQL.
Use `./setup-development.sh run --port 8001` to choose another port, and Ctrl-C to stop.
Rerun setup after changing `requirements.txt`. Select `.venv/bin/python` in your editor.
The pinned Python version lives in the repository-root `.python-version`, which
both projects read during setup.

## Network troubleshooting

Network access is restricted in some environments. If `main/setup-development.sh setup`
or the scraper's `scraper/setup-development.sh setup` fails while installing
packages from PyPI with DNS or connection errors, retry through the local HTTP
proxy:

```bash
export http_proxy=http://127.0.0.1:10808
export https_proxy=http://127.0.0.1:10808
```

`pip`, `uvicorn`, and other tools honor these variables, so export them in the
shell before rerunning setup. The proxy listens on the same host, so leave
`no_proxy`/`NO_PROXY` unchanged for `127.0.0.1` and `localhost`.

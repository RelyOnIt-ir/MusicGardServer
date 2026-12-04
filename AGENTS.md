# Repository Guidelines

## Service Architecture

MusicGardServer is a Python backend built around FastAPI and PostgreSQL. Its planned API supports browsing and searching a music catalog, streaming tracks, managing user accounts, and sharing public playlists. Store track metadata and source URLs in PostgreSQL. The audio stays on public music providers such as Music-Fa, Music-Del, and Ahangify; playback uses the provider’s audio URL.

Prioritize two features: scraping provider pages to discover tracks and audio URLs, and checking whether each provider is reachable. A reachable provider can still have a broken track link, so distinguish provider health from individual stream availability.

## Local development

From the repository root, with Bash and pyenv on your PATH:

```bash
./setup-development.sh setup   # Install the pinned Python if needed and prepare .venv
./setup-development.sh run     # Start Uvicorn with automatic reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API. From another terminal,
run `curl -fsS http://127.0.0.1:8000/health/live`; expect `{"status":"ok"}`.
This checks the API process only and requires no PostgreSQL or provider connection.
Configure `DATABASE_URL` as described in README.md and use `/health` to verify PostgreSQL.
Use `./setup-development.sh run --port 8001` to choose another port, and Ctrl-C to stop.
Rerun setup after changing `requirements.txt`. Select `.venv/bin/python` in your editor.

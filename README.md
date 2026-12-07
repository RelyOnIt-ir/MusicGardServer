# MusicGardServer
web server to auto scrape farsi music provider websites and use them as a host provider for musics to end user

The repository holds two independent services, each with its own `requirements.txt`
and development script:

- [`main/`](main/) - the FastAPI catalog API backed by PostgreSQL.
- [`scraper/`](scraper/) - the provider scraper service.

## Local development with Docker Compose

From the repository root, run `docker compose up -d --build --wait`. Compose
starts both apps with source reload, creates the catalog tables, and keeps
PostgreSQL data in a named volume. PostgreSQL is internal to the stack.
Both the Python and PostgreSQL images are pulled through `docker.arvancloud.ir`.
The app images use Python 3.13; the separate pyenv setup uses the repository pin.

Open the API at `http://127.0.0.1:8000/docs` and the scraper at
`http://127.0.0.1:8001/docs`. Set `API_PORT` or `SCRAPER_PORT` before startup
if those host ports are busy. Export `MUSICGARD_API_KEY` before startup to
enable track writes and the scraper importer. Check the services with:

```bash
curl -fsS http://127.0.0.1:8000/health/ready
curl -fsS http://127.0.0.1:8001/providers
```

Use `docker compose logs -f` for logs and `docker compose down` to stop the
stack while keeping the catalog.

## Local development with pyenv

Set `DATABASE_URL` to an existing PostgreSQL database before starting the API.
For example, after creating the database and granting the service user access:

```bash
export DATABASE_URL='postgresql://musicgard:YOUR_PASSWORD@127.0.0.1:5432/musicgard'
cd main
./setup-development.sh setup
./setup-development.sh run
```

Run `curl -i http://127.0.0.1:8000/health/ready` to verify the connection. A successful
`SELECT 1` returns HTTP 200 with `{"status":"ok","database":"ok"}`; a database
failure returns HTTP 503. Use `/health/live` to check the API process alone.

## Tracks

From `main/`, initialize the catalog tables in the configured PostgreSQL database:

```bash
.venv/bin/python -c 'from musicgard.database import Base, engine; import musicgard.music.models; Base.metadata.create_all(engine)'
```

`GET /tracks` and `GET /tracks/{id}` are public. The list is ordered by ID and
accepts `offset` (default 0) and `limit` (default 50, maximum 100).

Set `MUSICGARD_API_KEY` to a secret before starting the main service. Send it
in the `X-API-Key` header for `POST /tracks`, `PUT /tracks/{id}` (full
replacement), and `DELETE /tracks/{id}`. Without a configured key, writes
are disabled. For example, with the same key in your client shell:

```bash
curl -X POST http://127.0.0.1:8000/tracks \
  -H "X-API-Key: $MUSICGARD_API_KEY" -H 'Content-Type: application/json' \
  -d '{"title":"Example","provider":"music-fa","source_url":"https://example.org/song","audio_url":"https://example.org/song.mp3"}'
```

Optional fields include `cover_url`, `duration_seconds`, `release_date`,
`artist`, `genre_id`, `artist_ids`, and `category_ids`. Referenced IDs must
exist. An `artist` name creates an artist record when none with that name
exists, otherwise the existing record is reused, and the track is linked to it.

## Scraper service

The provider scraper runs as a separate web service in [`scraper/`](scraper/),
with its own `requirements.txt` and development script. It lists the supported
providers, serves their logos locally, checks provider reachability, and exposes
Music-Fa search. Its importer creates tracks through the main API using the
provider's MP3 URLs, preferring the lowest advertised bitrate. See
[`scraper/README.md`](scraper/README.md) for details.

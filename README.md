# MusicGardServer
web server to auto scrape farsi music provider websites and use them as a host provider for musics to end user

Set `DATABASE_URL` to an existing PostgreSQL database before starting the API.
For example, after creating the database and granting the service user access:

```bash
export DATABASE_URL='postgresql://musicgard:YOUR_PASSWORD@127.0.0.1:5432/musicgard'
./setup-development.sh setup
./setup-development.sh run
```

Run `curl -i http://127.0.0.1:8000/health` to verify the connection. A successful
`SELECT 1` returns HTTP 200 with `{"status":"ok","database":"ok"}`; a database
failure returns HTTP 503. Use `/health/live` to check the API process alone.

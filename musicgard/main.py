from fastapi import FastAPI

app = FastAPI(title="MusicGard")


@app.get("/health")
async def health() -> dict[str, str]:
    """Report whether the API process is responding."""
    return {"status": "ok"}

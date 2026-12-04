from contextlib import asynccontextmanager

from fastapi import FastAPI, Response, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from musicgard.database import SessionLocal, engine
from musicgard.music.tracks import router as tracks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(title="MusicGard", lifespan=lifespan)
app.include_router(tracks_router)


@app.get("/health/ready", responses={503: {"description": "PostgreSQL unavailable"}})
def health(response: Response) -> dict[str, str]:
    """Check whether the service can query PostgreSQL."""
    try:
        with SessionLocal() as session:
            session.execute(text("SELECT 1")).scalar_one()
    except SQLAlchemyError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unhealthy", "database": "unavailable"}
    return {"status": "ok", "database": "ok"}


@app.get("/health/live")
async def liveness() -> dict[str, str]:
    """Report whether the API process is responding."""
    return {"status": "ok"}

import hashlib
import re
from datetime import date, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from musicgard.auth import require_api_key
from musicgard.database import get_session
from musicgard.music.models import Artist, Category, Genre, Track

router = APIRouter(prefix="/tracks", tags=["Tracks"])
write_auth = [Depends(require_api_key)]
Database = Annotated[Session, Depends(get_session)]


class TrackInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=300)
    provider: str = Field(min_length=1, max_length=50)
    source_url: HttpUrl
    audio_url: HttpUrl
    cover_url: HttpUrl | None = None
    duration_seconds: int | None = Field(default=None, ge=0, le=2147483647)
    artist: str | None = Field(default=None, max_length=200)
    release_date: date | None = None
    genre_id: int | None = None
    artist_ids: list[int] = Field(default_factory=list)
    category_ids: list[int] = Field(default_factory=list)


class TrackOutput(TrackInput):
    id: int
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_track(cls, track: Track):
        return cls(
            **{name: getattr(track, name) for name in cls.model_fields
               if name not in {"artist", "artist_ids", "category_ids"}},
            artist=sorted((artist.name for artist in track.artists), key=str.casefold)[0]
            if track.artists else None,
            artist_ids=sorted(artist.id for artist in track.artists),
            category_ids=sorted(category.id for category in track.categories),
        )


def find_track(session: Session, track_id: int) -> Track:
    track = session.get(Track, track_id)
    if track is None:
        raise HTTPException(404, "Track not found")
    return track


def resolve_ids(session, model, ids):
    if not ids:
        return []
    rows = session.scalars(select(model).where(model.id.in_(set(ids)))).all()
    if len(rows) != len(set(ids)):
        raise HTTPException(422, f"Unknown {model.__tablename__} ID")
    return rows


def save_track(session: Session, track: Track, data: TrackInput) -> TrackOutput:
    if data.genre_id is not None and session.get(Genre, data.genre_id) is None:
        raise HTTPException(422, "Unknown genre ID")
    artists = resolve_ids(session, Artist, data.artist_ids)
    if data.artist:
        artist_name = data.artist.strip()
        artist = session.scalar(select(Artist).where(Artist.name == artist_name))
        if artist is None:
            slug_base = re.sub(r"[^\w-]+", "-", artist_name.lower(), flags=re.UNICODE).strip("-")
            slug = slug_base or "artist"
            if session.scalar(select(Artist.id).where(Artist.slug == slug)) is not None:
                suffix = hashlib.sha256(artist_name.encode("utf-8")).hexdigest()[:12]
                slug = f"{slug[:207]}-{suffix}"
            artist = Artist(name=artist_name, slug=slug[:220])
            session.add(artist)
            try:
                session.flush()
            except IntegrityError as exc:
                session.rollback()
                artist = session.scalar(select(Artist).where(Artist.name == artist_name))
                if artist is None:
                    raise HTTPException(409, "Artist conflicts with existing catalog data") from exc
        if artist not in artists:
            artists.append(artist)
    categories = resolve_ids(session, Category, data.category_ids)
    track.artists = artists
    track.categories = categories
    for field, value in data.model_dump(exclude={"artist", "artist_ids", "category_ids"}).items():
        setattr(track, field, str(value) if isinstance(value, HttpUrl) else value)
    session.add(track)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(409, "Track conflicts with existing catalog data") from exc
    return TrackOutput.from_track(track)


@router.get("")
def list_tracks(session: Database, offset: Annotated[int, Query(ge=0)] = 0,
                limit: Annotated[int, Query(ge=1, le=100)] = 50) -> list[TrackOutput]:
    query = (select(Track).options(selectinload(Track.artists), selectinload(Track.categories))
             .order_by(Track.id).offset(offset).limit(limit))
    return [TrackOutput.from_track(track) for track in session.scalars(query)]


@router.get("/{track_id}")
def get_track(track_id: int, session: Database) -> TrackOutput:
    return TrackOutput.from_track(find_track(session, track_id))


@router.post("", status_code=201, dependencies=write_auth)
def create_track(data: TrackInput, session: Database) -> TrackOutput:
    return save_track(session, Track(), data)


@router.put("/{track_id}", dependencies=write_auth)
def replace_track(track_id: int, data: TrackInput, session: Database) -> TrackOutput:
    return save_track(session, find_track(session, track_id), data)


@router.delete("/{track_id}", status_code=204, dependencies=write_auth)
def delete_track(track_id: int, session: Database) -> Response:
    session.delete(find_track(session, track_id))
    session.commit()
    return Response(status_code=204)

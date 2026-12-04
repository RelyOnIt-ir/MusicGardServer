import os

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


url = make_url(os.environ.get("DATABASE_URL", "postgresql://musicgard@localhost/musicgard"))
if url.drivername not in {"postgresql", "postgresql+pg8000"}:
    raise ValueError("DATABASE_URL must be a PostgreSQL URL")

engine = create_engine(
    url.set(drivername="postgresql+pg8000"),
    connect_args={"timeout": 3},
    pool_timeout=3,
)
SessionLocal = sessionmaker(bind=engine)


def get_session():
    with SessionLocal() as session:
        yield session

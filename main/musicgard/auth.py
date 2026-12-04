import os
from secrets import compare_digest
from typing import Annotated

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader


def require_api_key(
    key: Annotated[str | None, Security(APIKeyHeader(name="X-API-Key", auto_error=False))],
) -> None:
    expected = os.environ.get("MUSICGARD_API_KEY")
    if not expected or not key or not compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "Valid API key required", headers={"WWW-Authenticate": "APIKey"})

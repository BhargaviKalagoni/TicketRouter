
import os
import secrets

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

manager_header = APIKeyHeader(
    name="X-Manager-Key",
    auto_error=False
)

def require_manager(
    key: str | None = Security(manager_header)
):
    expected_key = os.getenv("MANAGER_API_KEY")

    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="Manager authentication unavailable"
        )

    if not key or not secrets.compare_digest(
        key.encode(), expected_key.encode()
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized manager access"
        )

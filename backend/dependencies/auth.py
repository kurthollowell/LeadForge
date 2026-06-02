from fastapi import Security, Depends, HTTPException, Header, status
from fastapi.security.api_key import APIKeyHeader
from sqlalchemy.orm import Session
from typing import Optional
from backend.core.config import SERVER_API_KEY
from backend.models import db_models
from backend.services import auth_service

API_KEY_NAME = "X-API-KEY"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


async def get_api_key(api_key: Optional[str] = Security(api_key_header)):
    """Optional API key check — adds the key to request if sent."""
    return api_key


async def get_api_key_strict(api_key: str = Security(api_key_header)):
    """Strict API key check — required for all endpoints."""
    if not SERVER_API_KEY:
        raise HTTPException(status_code=500, detail="Server API key not configured")
    if api_key != SERVER_API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key.")
    return api_key


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(db_models.get_db),
) -> db_models.User:
    """Resolve logged-in user from Bearer JWT. 401 if invalid."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    token = authorization.split(" ", 1)[1].strip()
    user_id = auth_service.decode_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(db_models.User).filter(db_models.User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    return user

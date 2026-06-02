from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.models import db_models, pydantic_models
from backend.services import auth_service
from backend.dependencies.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=pydantic_models.TokenResponse)
async def register(payload: pydantic_models.RegisterRequest, db: Session = Depends(db_models.get_db)):
    try:
        return auth_service.register_user(db, payload.email, payload.password, payload.name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=pydantic_models.TokenResponse)
async def login(payload: pydantic_models.LoginRequest, db: Session = Depends(db_models.get_db)):
    try:
        return auth_service.login_user(db, payload.email, payload.password)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/me")
async def me(user: db_models.User = Depends(get_current_user)):
    return {"id": user.id, "email": user.email, "name": user.name}

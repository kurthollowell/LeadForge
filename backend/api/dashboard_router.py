"""Dashboard stats endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.models import db_models, pydantic_models
from backend.dependencies.auth import get_api_key_strict

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
    dependencies=[Depends(get_api_key_strict)],
)


@router.get("", response_model=pydantic_models.DashboardStats)
async def dashboard(db: Session = Depends(db_models.get_db)):
    """Get summary statistics for the lead database."""
    total = db.query(db_models.Business).count()
    new_ = db.query(db_models.Business).filter(db_models.Business.status == "new").count()
    contacted = db.query(db_models.Business).filter(db_models.Business.status == "contacted").count()
    interested = db.query(db_models.Business).filter(db_models.Business.status == "interested").count()
    meetings = db.query(db_models.Business).filter(db_models.Business.status == "meeting").count()
    closed = db.query(db_models.Business).filter(db_models.Business.status == "closed").count()
    emails = db.query(db_models.EmailOutreach).filter(
        db_models.EmailOutreach.status == "sent"
    ).count()

    return {
        "total_leads": total,
        "new_leads": new_,
        "contacted": contacted,
        "interested": interested,
        "meetings_set": meetings,
        "closed": closed,
        "emails_sent": emails,
    }

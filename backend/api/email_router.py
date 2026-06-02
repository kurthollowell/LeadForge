"""Email generation and sending endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from backend.models import db_models, pydantic_models
from backend.services.email_service import generate_email, send_email
from backend.dependencies.auth import get_api_key_strict

router = APIRouter(
    prefix="/email",
    tags=["Email"],
    dependencies=[Depends(get_api_key_strict)],
)


@router.post("/generate", response_model=pydantic_models.EmailGenerateResponse)
async def generate_lead_email(
    payload: pydantic_models.EmailGenerateRequest,
    db: Session = Depends(db_models.get_db),
):
    """Generate a personalized sales email for a lead using AI."""
    lead = db.query(db_models.Business).filter(
        db_models.Business.id == payload.business_id
    ).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    result = generate_email(
        business_name=lead.name,
        industry=lead.industry,
        owner_name=lead.owner_name,
        location=f"{lead.city}, {lead.state}" if lead.city else None,
        rating=lead.rating,
        tone=payload.tone,
    )
    return result


@router.post("/send", response_model=pydantic_models.EmailOutreachResponse)
async def send_lead_email(
    payload: pydantic_models.EmailSendRequest,
    db: Session = Depends(db_models.get_db),
):
    """Send an email to a lead and log it."""
    lead = db.query(db_models.Business).filter(
        db_models.Business.id == payload.business_id
    ).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    # Save outreach record
    outreach = db_models.EmailOutreach(
        business_id=lead.id,
        business_name=lead.name,
        to_email=payload.to_email,
        subject=payload.subject,
        body=payload.body,
        ai_generated=True,
    )
    db.add(outreach)
    db.commit()
    db.refresh(outreach)

    # Send
    result = await send_email(
        to_email=payload.to_email,
        subject=payload.subject,
        body=payload.body,
    )

    # Update record with send status
    outreach.status = result.get("status", "error")
    import datetime
    if result.get("status") == "sent":
        outreach.sent_at = datetime.datetime.utcnow()
        lead.status = "contacted"
    db.commit()
    db.refresh(outreach)

    return outreach


@router.get("/history", response_model=List[pydantic_models.EmailOutreachResponse])
async def email_history(
    business_id: int = Query(None),
    limit: int = Query(50, le=200),
    db: Session = Depends(db_models.get_db),
):
    """View sent email history for a lead or all leads."""
    query = db.query(db_models.EmailOutreach)
    if business_id:
        query = query.filter(db_models.EmailOutreach.business_id == business_id)
    return query.order_by(db_models.EmailOutreach.id.desc()).limit(limit).all()

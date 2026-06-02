"""Lead enrichment endpoints — find owner info and contacts."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.models import db_models, pydantic_models
from backend.services.enrichment_service import enrich_and_update_lead
from backend.dependencies.auth import get_api_key_strict

router = APIRouter(
    prefix="/leads",
    tags=["Enrichment"],
    dependencies=[Depends(get_api_key_strict)],
)


@router.post("/{lead_id}/enrich")
async def enrich_lead(lead_id: int, db: Session = Depends(db_models.get_db)):
    """Enrich a lead with owner info from SOS data and other sources."""
    result = await enrich_and_update_lead(lead_id, db)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])

    lead = db.query(db_models.Business).filter(
        db_models.Business.id == lead_id
    ).first()

    return {
        "message": "Enrichment complete",
        "owner_name": lead.owner_name,
        "owner_phone": lead.owner_phone,
        "email": lead.email,
        "sources_checked": ["sos_colorado"],
    }

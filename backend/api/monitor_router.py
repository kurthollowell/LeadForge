"""New business registration monitor endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from backend.models import db_models, pydantic_models
from backend.services.monitor_service import run_monitor_and_save
from backend.dependencies.auth import get_api_key_strict

router = APIRouter(
    prefix="/monitor",
    tags=["Monitor"],
    dependencies=[Depends(get_api_key_strict)],
)


@router.post("/scan")
async def scan_new_businesses(
    since_days: int = Query(7, description="How many days back to search"),
    state: str = Query("CO", description="State to scan (currently only CO)"),
    db: Session = Depends(db_models.get_db),
):
    """Scan for newly registered businesses in the state SOS database.

    Matches against high-CC-volume industries and auto-creates leads.
    """
    result = await run_monitor_and_save(
        db=db,
        since_days=since_days,
        state=state,
    )
    return result


@router.post("/scan-and-enrich")
async def scan_and_enrich(
    since_days: int = Query(7),
    state: str = Query("CO"),
    db: Session = Depends(db_models.get_db),
):
    """Scan for new businesses AND enrich them in one pass."""
    from backend.services.enrichment_service import enrich_and_update_lead

    result = await run_monitor_and_save(db=db, since_days=since_days, state=state)

    enriched = 0
    if result.get("saved", 0) > 0:
        new_leads = db.query(db_models.Business).filter(
            db_models.Business.source == f"sos_{state.lower()}",
            db_models.Business.status == "new",
        ).order_by(db_models.Business.id.desc()).limit(result["saved"]).all()

        for lead in new_leads:
            await enrich_and_update_lead(lead.id, db)
            enriched += 1

    result["enriched"] = enriched
    return result

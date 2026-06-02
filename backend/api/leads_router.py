"""Lead discovery, management, and scoring endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional, List
from backend.models import db_models, pydantic_models
from backend.services.places_service import search_places_text
from backend.services.scoring_service import score_lead, prioritize_leads
from backend.dependencies.auth import get_api_key_strict

router = APIRouter(
    prefix="/leads",
    tags=["Leads"],
    dependencies=[Depends(get_api_key_strict)],
)


@router.post("/discover")
async def discover_leads(
    payload: pydantic_models.SearchRequest,
    db: Session = Depends(db_models.get_db),
):
    """Search Google Places for businesses matching criteria, score them, and save to DB."""
    try:
        results = await search_places_text(
            location=payload.location,
            industry=payload.industry,
            min_rating=payload.min_rating,
            max_results=payload.max_results,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not results:
        return {"message": "No businesses found", "count": 0, "leads": []}

    # Score and prioritize
    results = prioritize_leads(results)

    # Save to database (upsert by place_id)
    saved_count = 0
    for data in results:
        existing = db.query(db_models.Business).filter(
            db_models.Business.place_id == data["place_id"]
        ).first()
        if existing:
            for k, v in data.items():
                if v is not None:
                    setattr(existing, k, v)
        else:
            biz = db_models.Business(**data)
            db.add(biz)
        saved_count += 1

    db.commit()
    return {
        "message": f"Found and saved {saved_count} leads",
        "count": saved_count,
        "leads": results[:10],  # preview top 10
    }


@router.get("", response_model=pydantic_models.LeadListResponse)
async def list_leads(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    industry: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None, ge=0),
    status: Optional[str] = Query(None),
    sort_by: str = Query("score", pattern="^(score|rating|review_count|discovered_at)$"),
    db: Session = Depends(db_models.get_db),
):
    """List saved leads with filtering, sorting, and pagination."""
    query = db.query(db_models.Business)

    if industry:
        query = query.filter(db_models.Business.industry == industry)
    if min_score:
        query = query.filter(db_models.Business.score >= min_score)
    if status:
        query = query.filter(db_models.Business.status == status)

    total = query.count()
    sort_col = getattr(db_models.Business, sort_by, db_models.Business.score)
    leads = query.order_by(desc(sort_col)).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "leads": leads,
    }


@router.get("/{lead_id}", response_model=pydantic_models.BusinessResponse)
async def get_lead(lead_id: int, db: Session = Depends(db_models.get_db)):
    lead = db.query(db_models.Business).filter(db_models.Business.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.put("/{lead_id}", response_model=pydantic_models.BusinessResponse)
async def update_lead(
    lead_id: int,
    payload: pydantic_models.BusinessUpdate,
    db: Session = Depends(db_models.get_db),
):
    lead = db.query(db_models.Business).filter(db_models.Business.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    data = payload.dict(exclude_unset=True)
    for k, v in data.items():
        setattr(lead, k, v)
    db.commit()
    db.refresh(lead)
    return lead


@router.delete("/{lead_id}")
async def delete_lead(lead_id: int, db: Session = Depends(db_models.get_db)):
    lead = db.query(db_models.Business).filter(db_models.Business.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    db.delete(lead)
    db.commit()
    return {"message": "Lead deleted", "id": lead_id}


@router.post("/{lead_id}/rescore")
async def rescore_lead(lead_id: int, db: Session = Depends(db_models.get_db)):
    """Recalculate the score for a single lead."""
    lead = db.query(db_models.Business).filter(db_models.Business.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    result = score_lead(
        industry=lead.industry,
        rating=lead.rating,
        review_count=lead.review_count,
        price_level=lead.price_level,
    )
    lead.score = result["score"]
    lead.cc_volume_estimate = result["cc_volume_estimate"]
    db.commit()
    return {"score": result["score"], "cc_volume_estimate": result["cc_volume_estimate"]}

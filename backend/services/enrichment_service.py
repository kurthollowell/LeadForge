"""Lead enrichment: find owner info, business email, and phone using multiple sources."""

from typing import Optional, Dict
from sqlalchemy.orm import Session
from backend.models import db_models
from backend.services.sos_service import (
    search_colorado_business,
    extract_owner_info,
)


async def enrich_lead_from_sos(
    business_name: str,
    city: Optional[str] = None,
    state: Optional[str] = "CO",
) -> dict:
    """Look up a business in the Secretary of State database to find owner info.

    Args:
        business_name: Name of the business (e.g. "Corinne Denver")
        city: City to narrow search
        state: State (currently only CO supported)

    Returns:
        Dict with owner_name, owner_address, business_address, etc.
    """
    if state.upper() == "CO":
        results = await search_colorado_business(business_name, city)
        if results:
            # Take the best match (first result)
            return extract_owner_info(results[0])
        return {"owner_name": None, "owner_address": None, "entity_status": None}
    else:
        # Future: add other states
        print(f"SOS lookup not yet supported for state: {state}")
        return {"owner_name": None, "owner_address": None, "entity_status": None}


async def enrich_lead_from_website(website: Optional[str]) -> dict:
    """Try to find contact email and phone from the business website.

    For MVP, this is a simplified approach. Full implementation would
    use Playwright to browse the site and find contact pages.
    """
    # Placeholder for website scraping
    # Would look for: contact pages, email addresses in HTML, phone numbers
    return {"email": None, "phone": None}


async def enrich_single_lead(lead: db_models.Business) -> dict:
    """Run all enrichment sources on a single lead and return discovered info."""
    result = {"owner_name": None, "owner_phone": None, "email": None}

    # 1. SOS lookup (state registration)
    sos_data = await enrich_lead_from_sos(
        lead.name,
        lead.city,
        lead.state or "CO",
    )
    if sos_data.get("owner_name"):
        result["owner_name"] = sos_data["owner_name"]
    if sos_data.get("owner_address"):
        result["owner_address"] = sos_data["owner_address"]

    # 2. Website scrape (if available)
    if lead.website:
        web_data = await enrich_lead_from_website(lead.website)
        if web_data.get("email"):
            result["email"] = web_data["email"]

    return result


async def enrich_and_update_lead(lead_id: int, db: Session) -> Dict:
    """Enrich a lead and save results to DB. Returns what was found."""
    lead = db.query(db_models.Business).filter(
        db_models.Business.id == lead_id
    ).first()
    if not lead:
        return {"error": "Lead not found"}

    info = await enrich_single_lead(lead)
    updated = False

    if info.get("owner_name") and not lead.owner_name:
        lead.owner_name = info["owner_name"]
        updated = True
    if info.get("email") and not lead.email:
        lead.email = info["email"]
        updated = True

    if updated:
        import datetime
        lead.updated_at = datetime.datetime.utcnow()
        db.commit()

    return info

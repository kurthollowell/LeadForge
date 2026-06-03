"""New business registration monitor.

Polls state SOS databases for newly registered businesses,
matches them against target industries (by name keywords),
and auto-creates leads."""

from typing import List, Optional, Dict
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from backend.models import db_models
from backend.services.sos_service import get_new_businesses, extract_owner_info
from backend.services.scoring_service import score_lead

# Map industry types to keywords that might appear in business names
INDUSTRY_NAME_KEYWORDS: Dict[str, List[str]] = {
    "restaurant": ["restaurant", "cafe", "grill", "bistro", "eatery", "pizzeria", "diner",
                   "taqueria", "sushi", "pho", "burger", "kitchen", "bakery", "deli"],
    "bar": ["bar", "pub", "tavern", "lounge", "brewery", "taproom", "wine bar", "cocktail"],
    "salon": ["salon", "beauty", "barber", "nails", "nail", "spa", "lash", "waxing"],
    "gym": ["gym", "fitness", "crossfit", "yoga", "pilates", "martial arts"],
    "retail": ["boutique", "shop", "store", "market", "mercantile", "goods", "supply"],
    "medical": ["medical", "clinic", "healthcare", "wellness", "chiropractic", "physical therapy"],
    "dental": ["dentist", "dental", "orthodontist", "endodontist"],
    "auto_repair": ["auto repair", "mechanic", "garage", "auto shop", "tire", "detailing"],
    "pet_grooming": ["pet", "dog", "cat", "grooming", "boarding", "kennel", "veterinary"],
    "hotel": ["hotel", "motel", "inn", "lodge", "suites", "resort"],
    "grocery": ["grocery", "market", "supermarket", "natural foods", "butcher"],
}


def _match_industry(name: str) -> Optional[str]:
    """Try to match a business name to an industry based on keywords."""
    name_lower = name.lower()
    for industry, keywords in INDUSTRY_NAME_KEYWORDS.items():
        for kw in keywords:
            if kw in name_lower:
                return industry
    return None


async def discover_new_businesses(
    since_days: int = 7,
    state: str = "CO",
    limit: int = 100,
) -> List[Dict]:
    """Fetch recently registered businesses from SOS data.

    Args:
        since_days: How many days back to look
        state: State to search (only CO supported for now)

    Returns:
        List of dicts ready to convert to Business leads
    """
    since = (datetime.utcnow() - timedelta(days=since_days)).strftime("%Y-%m-%d")

    records = await get_new_businesses(since_date=since, state=state, limit=limit)

    leads = []
    for rec in records:
        name = rec.get("entityname", "")
        clean_name = name.split(",")[0].strip()

        # TN records already have industry assigned by get_new_businesses
        industry = rec.get("industry") or _match_industry(clean_name)
        if not industry:
            continue

        owner_info = extract_owner_info(rec, state)

        if state.upper() == "CO":
            addr = rec.get("principaladdress1", "")
            city = rec.get("principalcity", "")
            state_code = rec.get("principalstate", "")
            zip_code = rec.get("principalzipcode", "")
            entity_id = rec.get("entityid", "")
        else:  # TN
            full_addr = rec.get("principaladdress", "")
            # Parse address like "123 Main St, Nashville, TN 37201"
            addr = full_addr
            city = ""
            state_code = state.upper()
            zip_code = ""
            parts = [p.strip() for p in full_addr.split(",")]
            if len(parts) >= 2:
                city = parts[-2] if len(parts) >= 2 else ""
                # Last part might be "TN 37201"
                last = parts[-1] if len(parts) >= 1 else ""
                if " " in last and len(last) > 3:
                    state_code = last.split(" ")[0] if last.split(" ")[0].isalpha() else state_code
                    zip_code = last.split(" ")[-1] if last.split(" ")[-1].isdigit() else ""
            entity_id = rec.get("entity_id", "")

        scoring = score_lead(industry=industry, rating=None, review_count=0, price_level=None)

        lead = {
            "place_id": f"sos_{state}_{entity_id}",
            "name": clean_name.title(),
            "address": addr,
            "city": city,
            "state": state_code,
            "zip": zip_code,
            "industry": industry,
            "source": f"sos_{state.lower()}",
            "owner_name": owner_info.get("owner_name"),
            "owner_phone": owner_info.get("owner_phone"),
            "score": scoring["score"],
            "cc_volume_estimate": scoring["cc_volume_estimate"],
            "status": "new",
            "rating": None,
            "review_count": 0,
        }
        leads.append(lead)

    return leads


async def run_monitor_and_save(
    db: Session,
    since_days: int = 7,
    state: str = "CO",
) -> Dict:
    """Monitor for new businesses and save them as leads.

    Returns summary of what was found and saved.
    """
    new_leads = await discover_new_businesses(since_days=since_days, state=state)

    saved = 0
    skipped = 0
    for data in new_leads:
        # Deduplicate by place_id
        existing = db.query(db_models.Business).filter(
            db_models.Business.place_id == data["place_id"]
        ).first()
        if existing:
            skipped += 1
            continue

        biz = db_models.Business(**data)
        db.add(biz)
        saved += 1

    db.commit()

    return {
        "state": state,
        "since_days": since_days,
        "found": len(new_leads),
        "saved": saved,
        "skipped_duplicates": skipped,
        "industries_found": list(set(l.get("industry") for l in new_leads if l.get("industry"))),
    }

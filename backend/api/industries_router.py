"""Industry presets for lead discovery filters."""

from fastapi import APIRouter
from typing import List
from backend.models.pydantic_models import IndustryPreset
from backend.services.places_service import INDUSTRY_KEYWORDS
from backend.core.config import CC_VOLUME_WEIGHTS

router = APIRouter(prefix="/industries", tags=["Industries"])


PRESETS: List[IndustryPreset] = [
    IndustryPreset(
        key="restaurant",
        label="Restaurants & Food",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("restaurant", 0.95),
        keywords=INDUSTRY_KEYWORDS.get("restaurant", []),
    ),
    IndustryPreset(
        key="bar",
        label="Bars & Pubs",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("bar", 0.90),
        keywords=INDUSTRY_KEYWORDS.get("bar", []),
    ),
    IndustryPreset(
        key="nightclub",
        label="Nightclubs",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("nightclub", 0.90),
        keywords=INDUSTRY_KEYWORDS.get("nightclub", []),
    ),
    IndustryPreset(
        key="retail",
        label="Retail Stores",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("retail", 0.85),
        keywords=INDUSTRY_KEYWORDS.get("retail", []),
    ),
    IndustryPreset(
        key="grocery",
        label="Grocery & Supermarkets",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("grocery", 0.90),
        keywords=INDUSTRY_KEYWORDS.get("grocery", []),
    ),
    IndustryPreset(
        key="medical",
        label="Medical Practices",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("medical", 0.80),
        keywords=INDUSTRY_KEYWORDS.get("medical", []),
    ),
    IndustryPreset(
        key="dental",
        label="Dental Practices",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("dental", 0.80),
        keywords=INDUSTRY_KEYWORDS.get("dental", []),
    ),
    IndustryPreset(
        key="auto_repair",
        label="Auto Repair & Body Shops",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("auto_repair", 0.85),
        keywords=INDUSTRY_KEYWORDS.get("auto_repair", []),
    ),
    IndustryPreset(
        key="salon",
        label="Salons & Beauty",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("salon", 0.75),
        keywords=INDUSTRY_KEYWORDS.get("salon", []),
    ),
    IndustryPreset(
        key="gym",
        label="Gyms & Fitness Studios",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("gym", 0.70),
        keywords=INDUSTRY_KEYWORDS.get("gym", []),
    ),
    IndustryPreset(
        key="hotel",
        label="Hotels & Lodging",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("hotel", 0.95),
        keywords=INDUSTRY_KEYWORDS.get("hotel", []),
    ),
    IndustryPreset(
        key="pet_grooming",
        label="Pet Grooming & Boarding",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("pet_grooming", 0.70),
        keywords=INDUSTRY_KEYWORDS.get("pet_grooming", []),
    ),
    IndustryPreset(
        key="event_venue",
        label="Event Venues & Banquet Halls",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("event_venue", 0.85),
        keywords=INDUSTRY_KEYWORDS.get("event_venue", []),
    ),
    IndustryPreset(
        key="towing",
        label="Towing & Automotive Services",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("towing", 0.75),
        keywords=INDUSTRY_KEYWORDS.get("towing", []),
    ),
    IndustryPreset(
        key="dry_cleaning",
        label="Dry Cleaning & Laundry",
        cc_volume_weight=CC_VOLUME_WEIGHTS.get("dry_cleaning", 0.65),
        keywords=INDUSTRY_KEYWORDS.get("dry_cleaning", []),
    ),
]


@router.get("", response_model=List[IndustryPreset])
async def list_industries():
    """Get all industry presets with CC volume weights and search keywords."""
    return sorted(PRESETS, key=lambda x: x.cc_volume_weight, reverse=True)

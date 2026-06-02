"""Discover businesses via Google Places API (text search + nearby search)."""
import json
import httpx
from typing import Optional, List, Dict
from backend.core.config import GOOGLE_PLACES_API_KEY

PLACES_API_BASE = "https://maps.googleapis.com/maps/api/place"

# Industry keywords for Google search refinement
INDUSTRY_KEYWORDS: Dict[str, List[str]] = {
    "restaurant": ["restaurant", "diner", "bistro", "eatery", "cafe", "pizzeria", "grill"],
    "bar": ["bar", "pub", "tavern", "lounge", "brewery"],
    "nightclub": ["nightclub", "club", "dance club"],
    "retail": ["boutique", "store", "shop", "retail", "market", "mercantile"],
    "grocery": ["grocery", "supermarket", "market", "food store"],
    "convenience_store": ["convenience store", "gas station", "7-eleven"],
    "medical": ["medical", "doctor", "clinic", "physician", "healthcare"],
    "dental": ["dentist", "dental", "orthodontist"],
    "auto_repair": ["auto repair", "mechanic", "garage", "auto shop", "tire shop"],
    "salon": ["hair salon", "beauty salon", "nails", "nail salon"],
    "barber": ["barber", "barbershop"],
    "spa": ["spa", "day spa", "massage"],
    "gym": ["gym", "fitness", "fitness center", "crossfit", "yoga studio"],
    "hotel": ["hotel", "motel", "inn", "resort"],
    "lodging": ["lodging", "bed and breakfast"],
    "pet_grooming": ["pet grooming", "dog grooming", "pet salon"],
    "dry_cleaning": ["dry cleaning", "dry cleaner", "laundromat"],
    "laundry": ["laundry", "laundromat", "wash"],
    "towing": ["towing", "tow truck", "auto towing"],
    "event_venue": ["event venue", "banquet hall", "wedding venue", "conference center"],
}


def _industry_keywords(industry: Optional[str]) -> str:
    """Get search keywords for an industry, or empty string for all."""
    if industry and industry in INDUSTRY_KEYWORDS:
        return " " + " OR ".join(INDUSTRY_KEYWORDS[industry][:3])
    return ""


def _map_industry(categories: List[str]) -> Optional[str]:
    """Map Google Place types to our normalized industry."""
    type_str = " ".join(categories).lower()
    for industry, keywords in INDUSTRY_KEYWORDS.items():
        for kw in keywords:
            if kw in type_str:
                return industry
    return None


async def search_places_text(
    location: str,
    industry: Optional[str] = None,
    min_rating: float = 0,
    max_results: int = 20,
) -> List[Dict]:
    """Text-based search: 'restaurants in Denver, CO'"""
    if not GOOGLE_PLACES_API_KEY:
        raise ValueError("GOOGLE_PLACES_API_KEY not configured")

    kw = _industry_keywords(industry)
    query = f"{kw.strip()} in {location}" if kw else f"businesses in {location}"

    url = f"{PLACES_API_BASE}/textsearch/json"
    params = {"query": query, "key": GOOGLE_PLACES_API_KEY}
    if min_rating > 0:
        params["minprice"] = 0  # not ideal, but we filter post-query

    all_results = []
    async with httpx.AsyncClient() as client:
        while len(all_results) < max_results:
            resp = await client.get(url, params=params)
            data = resp.json()
            if data.get("status") not in ("OK", "ZERO_RESULTS"):
                print(f"Places API error: {data.get('status')} — {data.get('error_message', '')}")
                break

            for place in data.get("results", []):
                bus = _place_to_business(place)
                if min_rating > 0 and (bus["rating"] or 0) < min_rating:
                    continue
                bus["industry"] = _map_industry(place.get("types", []))
                all_results.append(bus)

            next_token = data.get("next_page_token")
            if not next_token or len(all_results) >= max_results:
                break
            params["pagetoken"] = next_token
            del params["query"]
            import asyncio
            await asyncio.sleep(2)  # Places API requires delay before using pagetoken

    return all_results[:max_results]


async def search_places_nearby(
    lat: float,
    lng: float,
    radius_meters: int = 5000,
    industry: Optional[str] = None,
    min_rating: float = 0,
    max_results: int = 20,
) -> List[Dict]:
    """Nearby search by lat/lng coordinates."""
    if not GOOGLE_PLACES_API_KEY:
        raise ValueError("GOOGLE_PLACES_API_KEY not configured")

    kw = _industry_keywords(industry)
    keyword = kw.strip() if kw else None

    url = f"{PLACES_API_BASE}/nearbysearch/json"
    params = {
        "location": f"{lat},{lng}",
        "radius": radius_meters,
        "key": GOOGLE_PLACES_API_KEY,
    }
    if keyword:
        params["keyword"] = keyword

    all_results = []
    async with httpx.AsyncClient() as client:
        while len(all_results) < max_results:
            resp = await client.get(url, params=params)
            data = resp.json()
            if data.get("status") not in ("OK", "ZERO_RESULTS"):
                print(f"Nearby search error: {data.get('status')}")
                break

            for place in data.get("results", []):
                bus = _place_to_business(place)
                if min_rating > 0 and (bus["rating"] or 0) < min_rating:
                    continue
                bus["industry"] = _map_industry(place.get("types", []))
                all_results.append(bus)

            next_token = data.get("next_page_token")
            if not next_token or len(all_results) >= max_results:
                break
            params["pagetoken"] = next_token
            import asyncio
            await asyncio.sleep(2)

    return all_results[:max_results]


async def get_place_details(place_id: str) -> Optional[Dict]:
    """Get detailed info (phone, website, hours, etc.) for a place."""
    url = f"{PLACES_API_BASE}/details/json"
    params = {
        "place_id": place_id,
        "fields": "name,formatted_address,formatted_phone_number,website,opening_hours,types,rating,user_ratings_total,price_level,geometry,address_components",
        "key": GOOGLE_PLACES_API_KEY,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()
        if data.get("status") != "OK":
            return None
        result = data.get("result", {})
        return result


def _place_to_business(place: dict) -> Dict:
    """Normalize a Google Place result to our business format."""
    addr_components = place.get("address_components", [])
    city = state = zip_code = None
    for comp in addr_components:
        types = comp.get("types", [])
        if "locality" in types:
            city = comp.get("long_name")
        elif "administrative_area_level_1" in types:
            state = comp.get("short_name")
        elif "postal_code" in types:
            zip_code = comp.get("long_name")

    geometry = place.get("geometry", {})
    loc = geometry.get("location", {})

    return {
        "place_id": place.get("place_id"),
        "name": place.get("name"),
        "address": place.get("formatted_address"),
        "city": city,
        "state": state,
        "zip": zip_code,
        "phone": place.get("formatted_phone_number"),
        "website": place.get("website"),
        "category": (place.get("types") or [None])[0],
        "rating": place.get("rating"),
        "review_count": place.get("user_ratings_total"),
        "price_level": place.get("price_level"),
        "lat": loc.get("lat"),
        "lng": loc.get("lng"),
        "source": "google_places",
        "industry": None,  # filled in by caller
    }

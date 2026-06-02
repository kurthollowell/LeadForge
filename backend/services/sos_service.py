"""Secretary of State business entity lookup.

Supports querying state SOS databases for business ownership info.
Implements CO (Colorado) via free Socrata open data API.
Add more states as needed."""

import httpx
from typing import Optional, List, Dict

# --- Colorado (free Socrata open data) ---
CO_SOCRATA_ENDPOINT = "https://data.colorado.gov/resource/4ykn-tg5h.json"
# Full dataset: Colorado Business Entities
# Fields: entityid, entityname, principaladdress1, principalcity, principalstate,
#         principalzipcode, mailingaddress1, mailingcity, mailingstate,
#         entitystatus, entitytype, entityformdate,
#         agentfirstname, agentlastname, agentmiddlename,
#         agentprincipaladdress1, agentprincipalcity, agentprincipalstate,
#         agentprincipalzipcode, agentmailingaddress1, etc.


async def search_colorado_business(
    business_name: str,
    city: Optional[str] = None,
) -> List[Dict]:
    """Search Colorado SOS by business name (fuzzy). Returns matching entities."""
    params = {
        "$limit": 10,
        "$order": "entityformdate DESC",
        "$where": f"entityname like '%{business_name.upper()}%'",
    }
    if city:
        params["$where"] += f" AND principalcity like '%{city.upper()}%'"

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(CO_SOCRATA_ENDPOINT, params=params)

    if resp.status_code != 200:
        print(f"CO SOS API error: {resp.status_code} — {resp.text[:200]}")
        return []

    return resp.json()


async def get_colorado_business_by_id(entity_id: str) -> Optional[Dict]:
    """Look up a specific CO business by entity ID."""
    params = {"entityid": entity_id}
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(CO_SOCRATA_ENDPOINT, params=params)
    if resp.status_code != 200:
        return None
    results = resp.json()
    return results[0] if results else None


async def get_new_colorado_businesses(
    since_date: str,
    limit: int = 50,
) -> List[Dict]:
    """Get businesses formed on or after a date (ISO format: YYYY-MM-DD)."""
    params = {
        "$limit": limit,
        "$order": "entityformdate DESC",
        "$where": f"entityformdate >= '{since_date}T00:00:00.000'",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(CO_SOCRATA_ENDPOINT, params=params)
    if resp.status_code != 200:
        return []
    return resp.json()


def extract_owner_info(sos_record: dict) -> dict:
    """Extract owner/officer info from a CO SOS record.

    The registered agent is listed as the point of contact.
    For small businesses (LLCs, sole props), the agent IS the owner.
    """
    first = sos_record.get("agentfirstname", "")
    last = sos_record.get("agentlastname", "")
    middle = sos_record.get("agentmiddlename", "")

    owner_name = f"{first} {middle} {last}".strip().replace("  ", " ")
    if not owner_name.strip():
        owner_name = None

    # Agent address (usually the owner's address for small businesses)
    agent_addr = sos_record.get("agentprincipaladdress1", "")
    agent_city = sos_record.get("agentprincipalcity", "")
    agent_state = sos_record.get("agentprincipalstate", "")
    agent_zip = sos_record.get("agentprincipalzipcode", "")

    # Principal address (business location)
    prin_addr = sos_record.get("principaladdress1", "")
    prin_city = sos_record.get("principalcity", "")
    prin_state = sos_record.get("principalstate", "")
    prin_zip = sos_record.get("principalzipcode", "")

    return {
        "owner_name": owner_name if owner_name else None,
        "owner_address": f"{agent_addr}, {agent_city}, {agent_state} {agent_zip}".strip(", ") if agent_addr else None,
        "business_address": f"{prin_addr}, {prin_city}, {prin_state} {prin_zip}".strip(", ") if prin_addr else None,
        "entity_status": sos_record.get("entitystatus"),
        "entity_type": sos_record.get("entitytype"),
        "formation_date": sos_record.get("entityformdate"),
        "entity_id": sos_record.get("entityid"),
        "sos_source": "colorado",
    }

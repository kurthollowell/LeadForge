"""Secretary of State business entity lookup.

Supports:
  - Colorado (CO): Free Socrata open data API
  - Tennessee (TN): Parsed from opengovus.com mirrors of TN SOS"""

import re
import asyncio
import httpx
from typing import Optional, List, Dict
from bs4 import BeautifulSoup

# ═══════════════════════════════════════════
# COLORADO — free Socrata open data API
# ═══════════════════════════════════════════

CO_SOCRATA_ENDPOINT = "https://data.colorado.gov/resource/4ykn-tg5h.json"


async def search_colorado_business(business_name: str, city: Optional[str] = None) -> List[Dict]:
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
        return []
    return resp.json()


async def get_colorado_business_by_id(entity_id: str) -> Optional[Dict]:
    params = {"entityid": entity_id}
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(CO_SOCRATA_ENDPOINT, params=params)
    if resp.status_code != 200:
        return None
    results = resp.json()
    return results[0] if results else None


async def get_new_colorado_businesses(since_date: str, limit: int = 50) -> List[Dict]:
    params = {
        "$limit": limit,
        "$order": "entityformdate DESC",
        "$where": f"entityformdate >= '{since_date}T00:00:00.000'",
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(CO_SOCRATA_ENDPOINT, params=params)
    if resp.status_code != 200:
        return []
    return resp.json()


# ═══════════════════════════════════════════
# TENNESSEE — parsed from opengovus.com
# ═══════════════════════════════════════════

TN_SEARCH_URL = "https://opengovus.com/tennessee-business"

_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
_TN_HEADERS = {"User-Agent": _UA}


async def search_tennessee_business(business_name: str) -> List[Dict]:
    """Search TN SOS via OpenGovUS by business name. Returns up to 100 results."""
    params = {"name": business_name}
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        resp = await client.get(TN_SEARCH_URL, params=params, headers=_TN_HEADERS)
    if resp.status_code != 200:
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    rows = soup.select("table.table tr")
    results = []
    for row in rows[1:]:
        cols = row.find_all("td")
        if len(cols) >= 3:
            link = cols[0].find("a")
            if link:
                href = link.get("href", "")
                results.append({
                    "entity_id": href.split("/")[-1],
                    "entityname": link.get_text(strip=True),
                    "principaladdress": cols[1].get_text(strip=True),
                    "formdate": cols[2].get_text(strip=True),
                })
    return results


async def get_tennessee_business_detail(entity_id: str) -> Optional[Dict]:
    """Get full detail for a TN business including registered agent (owner)."""
    url = f"{TN_SEARCH_URL}/{entity_id}"
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        resp = await client.get(url, headers=_TN_HEADERS)
    if resp.status_code != 200:
        return None

    soup = BeautifulSoup(resp.text, "html.parser")
    result = {"entity_id": entity_id}

    tables = soup.find_all("table", class_="table")
    if tables:
        for row in tables[0].find_all("tr"):
            cells = row.find_all("td")
            if len(cells) >= 2:
                key = cells[0].get_text(strip=True).lower().replace(" ", "_")
                result[key] = cells[1].get_text(strip=True)

    agent_heading = soup.find("h3", string=re.compile(r"Registered Agent", re.I))
    if agent_heading:
        agent_table = agent_heading.find_next("table", class_="table")
        if agent_table:
            for row in agent_table.find_all("tr"):
                cells = row.find_all("td")
                if len(cells) >= 2:
                    result[cells[0].get_text(strip=True).lower().replace(" ", "_")] = cells[1].get_text(strip=True)

    return result


def extract_tn_owner_info(detail: dict) -> dict:
    return {
        "owner_name": detail.get("agent_name") or None,
        "owner_address": detail.get("agent_address") or None,
        "business_address": detail.get("principal_address") or detail.get("principaladdress") or None,
        "entity_status": detail.get("status"),
        "entity_type": detail.get("filing_type"),
        "formation_date": detail.get("formed_date") or detail.get("formdate"),
        "entity_id": detail.get("entity_id"),
        "sos_source": "tennessee",
    }


# ═══════════════════════════════════════════
# SHARED — dispatch by state
# ═══════════════════════════════════════════

async def search_business(business_name: str, city: Optional[str] = None, state: str = "CO") -> List[Dict]:
    s = state.upper()
    if s == "CO":
        return await search_colorado_business(business_name, city)
    elif s == "TN":
        return await search_tennessee_business(business_name)
    return []


async def get_business_detail(entity_id: str, state: str = "CO") -> Optional[Dict]:
    s = state.upper()
    if s == "CO":
        return await get_colorado_business_by_id(entity_id)
    elif s == "TN":
        return await get_tennessee_business_detail(entity_id)
    return None


async def get_new_businesses(since_date: str, state: str = "CO", limit: int = 50) -> List[Dict]:
    """Get newly formed businesses for a state."""
    s = state.upper()
    if s == "CO":
        return await get_new_colorado_businesses(since_date, limit)
    elif s == "TN":
        return await _get_new_tn_businesses(since_date, limit)
    return []


async def _get_new_tn_businesses(since_date: str, limit: int) -> List[Dict]:
    """Find TN businesses via concurrent keyword searches."""
    from backend.services.monitor_service import INDUSTRY_NAME_KEYWORDS

    # All keyword searches run concurrently
    async def _search(industry: str, keyword: str) -> List[Dict]:
        results = await search_tennessee_business(keyword)
        for r in results:
            r["industry"] = industry
        return results

    tasks = []
    for industry, keywords in list(INDUSTRY_NAME_KEYWORDS.items())[:6]:  # top 6 industries
        tasks.append(_search(industry, keywords[0]))

    all_batches = await asyncio.gather(*tasks, return_exceptions=True)

    seen_ids = set()
    all_results = []
    for batch in all_batches:
        if isinstance(batch, Exception):
            continue
        for r in batch:
            eid = r.get("entity_id", "")
            if eid and eid not in seen_ids:
                seen_ids.add(eid)
                all_results.append(r)

    return all_results[:limit]


def extract_owner_info(sos_record: dict, state: str = "CO") -> dict:
    s = state.upper()
    if s == "CO":
        return _extract_co_owner(sos_record)
    elif s == "TN":
        return extract_tn_owner_info(sos_record)
    return {"owner_name": None}


def _extract_co_owner(sos_record: dict) -> dict:
    first = sos_record.get("agentfirstname", "")
    last = sos_record.get("agentlastname", "")
    middle = sos_record.get("agentmiddlename", "")
    owner_name = f"{first} {middle} {last}".strip().replace("  ", " ").strip() or None
    agent_addr = sos_record.get("agentprincipaladdress1", "")
    agent_city = sos_record.get("agentprincipalcity", "")
    agent_state = sos_record.get("agentprincipalstate", "")
    agent_zip = sos_record.get("agentprincipalzipcode", "")
    return {
        "owner_name": owner_name,
        "owner_address": f"{agent_addr}, {agent_city}, {agent_state} {agent_zip}".strip(", ") if agent_addr else None,
        "entity_status": sos_record.get("entitystatus"),
        "entity_type": sos_record.get("entitytype"),
        "formation_date": sos_record.get("entityformdate"),
        "entity_id": sos_record.get("entityid"),
        "sos_source": "colorado",
    }

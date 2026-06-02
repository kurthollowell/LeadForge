"""Lead scoring: rank businesses by estimated credit card revenue potential."""

from backend.core.config import CC_VOLUME_WEIGHTS


def score_lead(
    industry: str = None,
    rating: float = None,
    review_count: int = None,
    price_level: int = None,
) -> dict:
    """
    Calculate a composite lead score (0-100) and estimated monthly CC volume.

    Factors:
      - Industry weight (how CC-intensive is this industry)
      - Rating score (4.5+ is premium)
      - Review count (more reviews = more volume)
      - Price level (higher prices = higher transaction values)
    """
    score = 0.0
    details = {}

    # 1. Industry weight (0-35 points)
    industry_weight = CC_VOLUME_WEIGHTS.get(industry, 0.5) if industry else 0.5
    industry_score = industry_weight * 35
    score += industry_score
    details["industry_score"] = round(industry_score, 1)

    # 2. Rating score (0-25 points)
    if rating:
        rating_score = min((rating / 5.0) * 25, 25)
    else:
        rating_score = 12.5  # neutral if unknown
    score += rating_score
    details["rating_score"] = round(rating_score, 1)

    # 3. Review count proxy (0-25 points)
    # More reviews ≈ more customer volume ≈ more CC transactions
    if review_count:
        if review_count >= 500:
            review_score = 25
        elif review_count >= 200:
            review_score = 20
        elif review_count >= 100:
            review_score = 15
        elif review_count >= 50:
            review_score = 10
        elif review_count >= 10:
            review_score = 5
        else:
            review_score = 2
    else:
        review_score = 5  # small bonus for being discoverable
    score += review_score
    details["review_score"] = review_score

    # 4. Price level (0-15 points)
    if price_level is not None:
        price_score = min(price_level * 5, 15)
    else:
        price_score = 7.5
    score += price_score
    details["price_score"] = round(price_score, 1)

    # Cap at 100
    score = min(score, 100)
    details["total_score"] = round(score, 1)

    # Estimate monthly CC volume
    vol_estimate = _estimate_cc_volume(industry_weight, rating, review_count, price_level)
    details["cc_volume_estimate"] = vol_estimate

    return {
        "score": round(score, 1),
        "cc_volume_estimate": vol_estimate,
        "details": details,
    }


def _estimate_cc_volume(
    industry_weight: float,
    rating: float,
    review_count: int,
    price_level: int,
) -> float:
    """Rough monthly CC volume estimate in USD."""
    base = industry_weight * 50000  # base from industry
    rating_mult = 1.0 + ((rating or 4.0) - 3.0) * 0.25  # 4.0 rating = 1.25x
    review_mult = 1.0 + min((review_count or 10) / 100, 2.0)  # cap at 3x
    price_mult = 1.0 + (price_level or 1) * 0.15  # each price level = +15%

    estimate = base * rating_mult * review_mult * price_mult
    return round(estimate, 2)


def prioritize_leads(leads: list[dict]) -> list[dict]:
    """Sort leads by score descending, with scored attached."""
    for lead in leads:
        result = score_lead(
            industry=lead.get("industry"),
            rating=lead.get("rating"),
            review_count=lead.get("review_count"),
            price_level=lead.get("price_level"),
        )
        lead["score"] = result["score"]
        lead["cc_volume_estimate"] = result["cc_volume_estimate"]
    leads.sort(key=lambda x: x.get("score", 0) or 0, reverse=True)
    return leads

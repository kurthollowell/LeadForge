from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# --- Auth ---
class RegisterRequest(BaseModel):
    email: str
    password: str
    name: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


# --- Search / Discovery ---
class SearchRequest(BaseModel):
    location: str
    radius_meters: int = 5000
    industry: Optional[str] = None
    min_rating: float = 4.0
    max_results: int = 50


class SearchTargetCreate(BaseModel):
    name: str
    location: str
    radius_meters: int = 5000
    industry: Optional[str] = None
    min_rating: float = 4.0
    max_results: int = 50


class SearchTargetResponse(BaseModel):
    id: int
    name: Optional[str]
    location: str
    radius_meters: int
    industry: Optional[str]
    min_rating: float
    max_results: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# --- Business / Lead ---
class BusinessResponse(BaseModel):
    id: int
    place_id: str
    name: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    category: Optional[str] = None
    rating: Optional[float] = None
    review_count: Optional[int] = None
    price_level: Optional[int] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    owner_name: Optional[str] = None
    owner_phone: Optional[str] = None
    source: str = "google_places"
    cc_volume_estimate: Optional[float] = None
    score: Optional[float] = None
    email: Optional[str] = None
    status: str = "new"
    notes: Optional[str] = None
    discovered_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BusinessUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    email: Optional[str] = None
    owner_name: Optional[str] = None
    owner_phone: Optional[str] = None
    next_follow_up: Optional[datetime] = None


# --- Email ---
class EmailGenerateRequest(BaseModel):
    business_id: int
    tone: str = "professional"   # professional / friendly / urgent


class EmailGenerateResponse(BaseModel):
    subject: str
    body: str


class EmailSendRequest(BaseModel):
    business_id: int
    subject: str
    body: str
    to_email: str


class EmailOutreachResponse(BaseModel):
    id: int
    business_id: int
    business_name: Optional[str] = None
    to_email: str
    subject: str
    body: str
    ai_generated: bool
    sent_at: Optional[datetime] = None
    status: str

    class Config:
        from_attributes = True


# --- Dashboard ---
class DashboardStats(BaseModel):
    total_leads: int
    new_leads: int
    contacted: int
    interested: int
    meetings_set: int
    closed: int
    emails_sent: int


# --- Industry presets ---
class IndustryPreset(BaseModel):
    key: str
    label: str
    cc_volume_weight: float
    keywords: List[str]


# --- Lead list with pagination ---
class LeadListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    leads: List[BusinessResponse]

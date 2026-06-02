from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, JSON
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.core.config import DATABASE_URL
import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    password_hash = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class SearchTarget(Base):
    """A saved search configuration — city/zip + industry + radius."""
    __tablename__ = "search_targets"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)                    # e.g. "Denver Restaurants"
    location = Column(String, nullable=False)                # e.g. "Denver, CO"
    radius_meters = Column(Integer, default=5000)            # 5km default
    industry = Column(String, nullable=True)                 # e.g. "restaurant" or null for all
    min_rating = Column(Float, default=4.0)
    max_results = Column(Integer, default=50)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Business(Base):
    """A discovered business lead."""
    __tablename__ = "businesses"
    id = Column(Integer, primary_key=True, index=True)
    place_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    address = Column(String, nullable=True)
    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    zip = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    website = Column(String, nullable=True)
    industry = Column(String, nullable=True)                 # normalized industry tag
    category = Column(String, nullable=True)                 # raw Google category
    rating = Column(Float, nullable=True)
    review_count = Column(Integer, nullable=True)
    price_level = Column(Integer, nullable=True)             # 0-4 (Google's scale)
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    owner_name = Column(String, nullable=True)               # discovered via enrichment
    owner_phone = Column(String, nullable=True)              # discovered via enrichment
    source = Column(String, default="google_places")
    
    # Scoring
    cc_volume_estimate = Column(Float, nullable=True)        # estimated monthly CC volume
    score = Column(Float, nullable=True, index=True)         # composite lead score 0-100
    
    # Reach status
    email = Column(String, nullable=True)                    # business email if found
    status = Column(String, default="new")                   # new/contacted/interested/meeting/closed/lost
    notes = Column(Text, nullable=True)
    next_follow_up = Column(DateTime, nullable=True)
    
    discovered_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)


class EmailOutreach(Base):
    """Record of an email sent to a lead."""
    __tablename__ = "email_outreach"
    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, index=True, nullable=False)
    business_name = Column(String, nullable=True)
    to_email = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    ai_generated = Column(Boolean, default=True)
    sent_at = Column(DateTime, nullable=True)
    opened_at = Column(DateTime, nullable=True)
    replied_at = Column(DateTime, nullable=True)
    status = Column(String, default="draft")                 # draft/sent/opened/replied/bounced


# --- Engine setup ---
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

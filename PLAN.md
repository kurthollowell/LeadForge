# LeadForge — Credit Card Sales Lead Generation Platform

## Vision
A lead intelligence platform that discovers, enriches, and prioritizes privately owned businesses for credit card processing sales, then helps you reach out with personalized emails.

---

## Feature Roadmap

### Phase 1 — MVP ✅
- [x] Project scaffold (FastAPI + React)
- [x] **Market Discovery** — Search for businesses by location + industry via Google Places API
- [x] **Lead Database** — Store businesses with name, address, phone, rating, owner info
- [x] **Lead Scoring** — Score/rank leads by CC volume potential (industry, rating, reviews)
- [x] **Industry Presets** — 15 high-CC-volume industries with weights
- [x] **Basic UI** — Dashboard, Discover, Lead list, Lead detail
- [x] **Email Generation** — AI-personalized email drafts using Gemini
- [x] **Email Sending** — SendGrid integration
- [x] **Owner Discovery** — SOS business registration lookup (CO via free Socrata API)
- [x] **New Business Monitor** — Auto-detect newly registered businesses matching target industries

### Phase 2 — Next
- [ ] **Owner Enrichment** — Business website scraping for email/phone
- [ ] **More States** — Add SOS support for more states (NY, TX, FL, CA)
- [ ] **Campaign Management** — Group leads into campaigns, track email opens/replies
- [ ] **Follow-up Automation** — Scheduled follow-up emails
- [ ] **Export** — CSV/Excel export of leads
- [ ] **Keyword Tuning** — Better industry detection from business names
- [ ] **Map View** — Visualize leads on a map

### Phase 3 — Advanced
- [ ] **Web Scraper Engine** — Custom scraping from Yelp, Yellow Pages, etc.
- [ ] **Competitor Detection** — Detect which processor they currently use
- [ ] **Smart Scheduling** — Email timing optimization
- [ ] **Call Script Generator** — AI-generated phone scripts per lead
- [ ] **Analytics Dashboard** — Conversion rates, most effective industries/locations
- [ ] **Multi-user** — Team support

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python FastAPI |
| Frontend | React + Tailwind CSS |
| Database | SQLite (MVP) → PostgreSQL (prod) |
| AI | Google Gemini (email personalization) |
| Maps/Places | Google Places API (business discovery) |
| Email | SendGrid / SMTP |
| Auth | JWT + API key (same pattern as AIStockTrader) |

---

## High-CC-Volume Industries (Presets)

- Restaurants & Food Trucks
- Bars & Nightclubs
- Retail Stores (boutiques, grocery, convenience)
- Medical & Dental Practices
- Auto Repair & Body Shops
- Salons, Barbershops & Spas
- Gyms & Fitness Studios
- Hotels & Lodging
- E-commerce / Online Stores
- Professional Services (lawyers, accountants)
- Towing & Automotive Services
- Pet Grooming & Boarding
- Laundry & Dry Cleaning
- Event Venues

---

## Database Schema (MVP)

```
Location (search target)
  - id, name, city, state, zip, radius_miles

Business (lead)
  - id, name, address, city, state, zip, phone, website
  - industry, rating, review_count, price_level
  - owner_name, owner_phone (Phase 2)
  - credit_card_volume_estimate, score
  - source (google_maps, yelp, etc.)
  - place_id, lat, lng
  - discovered_at, updated_at

LeadStatus
  - id, business_id, status (new/contacted/interested/meeting/closed/not_interested)
  - notes, next_follow_up

EmailCampaign / Email
  - id, business_id, subject, body, sent_at, opened_at, replied_at
  - campaign_id (Phase 2)
```

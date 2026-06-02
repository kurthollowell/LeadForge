# LeadForge — Credit Card Sales Lead Generation Platform

## Vision
A lead intelligence platform that discovers, enriches, and prioritizes privately owned businesses for credit card processing sales, then helps you reach out with personalized emails.

---

## Feature Roadmap

### Phase 1 — MVP (Now)
- [x] Project scaffold (FastAPI + React)
- [ ] **Market Discovery** — Search for businesses by location + industry using Google Maps/Places API
- [ ] **Lead Database** — Store businesses with name, address, phone, rating, owner info
- [ ] **Lead Scoring** — Score/rank leads by credit card revenue potential, rating, review count
- [ ] **Industry Presets** — Pre-configured high-CC-volume industries (restaurants, retail, medical/dental, auto repair, salons, etc.)
- [ ] **Basic UI** — Search page, lead list, lead detail view
- [ ] **Email Generation** — AI-personalized email drafts using Gemini
- [ ] **Email Sending** — Send via SendGrid / SMTP (one-off or batch)

### Phase 2 — Enhanced
- [ ] **Owner Discovery** — Find business owner name & contact info via additional data sources
- [ ] **Campaign Management** — Group leads into campaigns, track email opens/replies
- [ ] **Follow-up Automation** — Scheduled follow-up emails
- [ ] **Lead Status Tracking** — Pipeline stages (new → contacted → interested → meeting set → closed)
- [ ] **Export** — CSV/Excel export of leads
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

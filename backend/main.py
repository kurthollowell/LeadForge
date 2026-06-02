import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.models.db_models import init_db
from backend.api import (
    auth_router,
    leads_router,
    email_router,
    industries_router,
    dashboard_router,
    enrich_router,
    monitor_router,
)

app = FastAPI(title="LeadForge — Credit Card Sales Lead Platform")

# CORS
_origins_env = os.getenv("CORS_ALLOW_ORIGINS", "").strip()
if _origins_env:
    _allow_origins = [o.strip() for o in _origins_env.split(",") if o.strip()]
    _origin_regex = None
else:
    _allow_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
    _origin_regex = r"https://.*\.trycloudflare\.com"

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_origin_regex=_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup():
    init_db()
    print("[startup] Database tables created / verified")


@app.get("/")
async def root():
    return {"message": "Welcome to LeadForge API — Credit Card Sales Lead Platform"}


# Routers
app.include_router(auth_router.router, prefix="/api/v1")
app.include_router(leads_router.router, prefix="/api/v1")
app.include_router(email_router.router, prefix="/api/v1")
app.include_router(industries_router.router, prefix="/api/v1")
app.include_router(dashboard_router.router, prefix="/api/v1")
app.include_router(enrich_router.router, prefix="/api/v1")
app.include_router(monitor_router.router, prefix="/api/v1")

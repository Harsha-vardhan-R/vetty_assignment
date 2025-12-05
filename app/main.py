from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health, auth
from config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="REST API for fetching cryptocurrency market updates from CoinGecko",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(auth.router, prefix="/api", tags=["Auth"])

@app.get("/")
async def root():
    return {
        "message": "Cryptocurrency Market API",
        "version": settings.app_version,
        "docs": "/docs",
    }

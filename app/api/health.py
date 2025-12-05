from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.coingecko.coingecko import coingecko_
from config import settings

router = APIRouter()

class HealthResponse(BaseModel):
    status: str
    version: str
    service: str
    coingecko: dict

@router.get("/health", response_model=HealthResponse)
async def health_check():
    try:
        result = await coingecko_.get_coin_by_id("bitcoin", vs_currencies=["usd"])
        coingecko_status = {
            "status": "healthy",
            "ping": True
        }
    except Exception as e:
        coingecko_status = {
            "status": "unhealthy",
            "error": str(e)[:100],
            "ping": False
        }
    
    overall_status = "healthy" if coingecko_status["status"] == "healthy" else "degraded"
    
    return HealthResponse(
        status=overall_status,
        version=settings.app_version,
        service=settings.app_name,
        coingecko=coingecko_status,
    )
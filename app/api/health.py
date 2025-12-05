from fastapi import APIRouter
from pydantic import BaseModel

from config import settings

router = APIRouter()

class HealthResponse(BaseModel):
    status: str
    version: str
    service: str

@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        service=settings.app_name,
    )
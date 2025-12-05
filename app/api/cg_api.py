from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from app.api.auth import get_current_user
from app.coingecko.coingecko import coingecko_

router = APIRouter()

class CoinResponse(BaseModel):
    id: str
    symbol: str
    name: str

class CoinListResponse(BaseModel):
    coins: List[CoinResponse]
    page: int
    per_page: int
    total: int
    total_pages: int

class MarketData(BaseModel):
    inr: Optional[float] = None
    cad: Optional[float] = None
    inr_market_cap: Optional[float] = None
    cad_market_cap: Optional[float] = None
    inr_24h_vol: Optional[float] = None
    cad_24h_vol: Optional[float] = None
    inr_24h_change: Optional[float] = None
    cad_24h_change: Optional[float] = None
    last_updated_at: Optional[int] = None

class CoinDetailResponse(BaseModel):
    id: str
    symbol: str
    name: str
    market_data: dict

@router.get("/", response_model=CoinListResponse)
async def list_coins(
    page_num: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=250, description="Items per page"),
    current_user: dict = Depends(get_current_user),
):
    try:
        result = await coingecko_.get_all_coins(page=page_num, per_page=per_page)
        return CoinListResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching coins: {str(e)}")

@router.get("/{coin_id}", response_model=CoinDetailResponse)
async def get_coin(
    coin_id: str,
    current_user: dict = Depends(get_current_user),
):
    try:
        result = await coingecko_.get_coin_by_id(
            coin_id=coin_id, vs_currencies=["inr", "cad"]
        )
        if not result.get("id"):
            raise HTTPException(status_code=404, detail="Coin not found")
        return CoinDetailResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error fetching coin data: {str(e)}"
        )
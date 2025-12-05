from typing import Any, Dict, List, Optional
import httpx
from config import settings

class CoinGecko:

    def __init__(self):
        self.base_url = settings.coingecko_api_url
        self.client = httpx.AsyncClient(timeout=30.0)

    async def get_all_coins(
        self, page: int = 1, per_page: int = 10
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/coins/list"
        response = await self.client.get(url)
        response.raise_for_status()
        all_coins = response.json()

        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_coins = all_coins[start_idx:end_idx]

        return {
            "coins": paginated_coins,
            "page": page,
            "per_page": per_page,
            "total": len(all_coins),
            "total_pages": (len(all_coins) + per_page - 1) // per_page,
        }

    async def get_categories(self) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/coins/categories"
        response = await self.client.get(url)
        response.raise_for_status()
        return response.json()

    async def get_coin_by_id(
        self, coin_id: str, vs_currencies: List[str] = None
    ) -> Dict[str, Any]:
        if vs_currencies is None:
            vs_currencies = ["inr", "cad"]

        currencies_str = ",".join(vs_currencies)
        url = f"{self.base_url}/coins/{coin_id}"
        params = {
            "localization": "false",
            "tickers": "false",
            "market_data": "true",
            "community_data": "false",
            "developer_data": "false",
            "sparkline": "false",
        }

        response = await self.client.get(url, params=params)
        response.raise_for_status()
        coin_data = response.json()

        market_url = f"{self.base_url}/simple/price"
        market_params = {
            "ids": coin_id,
            "vs_currencies": currencies_str,
            "include_market_cap": "true",
            "include_24hr_vol": "true",
            "include_24hr_change": "true",
            "include_last_updated_at": "true",
        }

        market_response = await self.client.get(market_url, params=market_params)
        market_response.raise_for_status()
        market_data = market_response.json()

        result = {
            "id": coin_data.get("id"),
            "symbol": coin_data.get("symbol"),
            "name": coin_data.get("name"),
            "market_data": {},
        }

        if coin_id in market_data:
            result["market_data"] = market_data[coin_id]

        return result

    async def get_coins_by_category(
        self,
        category_id: str,
        page: int = 1,
        per_page: int = 10,
        vs_currencies: List[str] = None,
    ) -> Dict[str, Any]:
        if vs_currencies is None:
            vs_currencies = ["inr", "cad"]

        url = f"{self.base_url}/coins/categories/{category_id}"
        response = await self.client.get(url)
        response.raise_for_status()
        category_data = response.json()

        coins_list = category_data.get("coins", [])

        # Pagination...........
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_coins = coins_list[start_idx:end_idx]

        if paginated_coins:
            coin_ids = [coin["id"] for coin in paginated_coins]
            currencies_str = ",".join(vs_currencies)
            market_url = f"{self.base_url}/simple/price"
            market_params = {
                "ids": ",".join(coin_ids),
                "vs_currencies": currencies_str,
                "include_market_cap": "true",
                "include_24hr_vol": "true",
                "include_24hr_change": "true",
                "include_last_updated_at": "true",
            }

            market_response = await self.client.get(market_url, params=market_params)
            market_response.raise_for_status()
            market_data = market_response.json()

            # Combine data
            for coin in paginated_coins:
                coin_id = coin["id"]
                if coin_id in market_data:
                    coin["market_data"] = market_data[coin_id]
                else:
                    coin["market_data"] = {}

        return {
            "category": category_id,
            "coins": paginated_coins,
            "page": page,
            "per_page": per_page,
            "total": len(coins_list),
            "total_pages": (len(coins_list) + per_page - 1) // per_page,
        }

    async def health_check(self) -> Dict[str, Any]:
        try:
            url = f"{self.base_url}/ping"
            response = await self.client.get(url, timeout=5.0)
            return {
                "status": "healthy" if response.status_code == 200 else "unhealthy",
                "status_code": response.status_code,
            }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    async def close(self):
        await self.client.aclose()

coingecko_ = CoinGecko()
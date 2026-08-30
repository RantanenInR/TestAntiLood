from dataclasses import dataclass
from decimal import Decimal

import httpx

from app.exchanges.base import ExchangeClient, Ticker


@dataclass(slots=True)
class BinanceTicker(Ticker):
    exchange: str
    symbol: str
    price: Decimal
    quote_volume: Decimal | None


@dataclass(slots=True)
class BinanceOrderBookLevel:
    price: Decimal
    quantity: Decimal


class BinanceClient(ExchangeClient):
    name = "binance"

    def __init__(self, base_url: str) -> None:
        self._client = httpx.AsyncClient(base_url=base_url, timeout=10.0)

    async def fetch_ticker(self, symbol: str) -> BinanceTicker:
        response = await self._client.get("/api/v3/ticker/24hr", params={"symbol": symbol})
        response.raise_for_status()
        payload = response.json()
        return BinanceTicker(
            exchange=self.name,
            symbol=symbol,
            price=Decimal(payload["lastPrice"]),
            quote_volume=Decimal(payload["quoteVolume"]),
        )

    async def fetch_order_book(
        self, symbol: str, limit: int = 1000
    ) -> tuple[int, list[BinanceOrderBookLevel], list[BinanceOrderBookLevel]]:
        response = await self._client.get("/api/v3/depth", params={"symbol": symbol, "limit": limit})
        response.raise_for_status()
        payload = response.json()

        def parse_levels(levels: list[list[str]]) -> list[BinanceOrderBookLevel]:
            return [
                BinanceOrderBookLevel(price=Decimal(price), quantity=Decimal(quantity))
                for price, quantity in levels
            ]

        return int(payload["lastUpdateId"]), parse_levels(payload["bids"]), parse_levels(payload["asks"])

    async def close(self) -> None:
        await self._client.aclose()

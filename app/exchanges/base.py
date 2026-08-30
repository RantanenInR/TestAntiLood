from abc import ABC, abstractmethod
from decimal import Decimal


class Ticker(ABC):
    exchange: str
    symbol: str
    price: Decimal
    quote_volume: Decimal | None


class ExchangeClient(ABC):
    name: str

    @abstractmethod
    async def fetch_ticker(self, symbol: str) -> Ticker:
        """Return the newest ticker for one exchange-specific symbol."""

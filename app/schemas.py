from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class MarketTickRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    exchange: str
    symbol: str
    price: Decimal
    quote_volume: Decimal | None
    recorded_at: datetime

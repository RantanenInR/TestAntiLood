from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class OrderBookBinRead(BaseModel):
    price_from: Decimal
    price_to: Decimal
    quantity: Decimal
    notional: Decimal


class OrderBookLevelRead(BaseModel):
    price: Decimal
    quantity: Decimal
    notional: Decimal


class OrderBookRead(BaseModel):
    exchange: str
    symbol: str
    current_price: Decimal
    min_price: Decimal
    max_price: Decimal
    bin_size: Decimal
    last_update_id: int
    fetched_at: datetime
    bid_order_count: int
    ask_order_count: int
    bids: list[OrderBookBinRead]
    asks: list[OrderBookBinRead]
    largest_bids: list[OrderBookLevelRead]
    largest_asks: list[OrderBookLevelRead]

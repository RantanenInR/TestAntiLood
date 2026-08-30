from decimal import Decimal
from fastapi import APIRouter, HTTPException, Query

from app.schemas import OrderBookRead
from app.services.order_book import get_order_book

router = APIRouter(prefix="/api")


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/order-book", response_model=OrderBookRead)
async def get_btc_order_book(
    symbol: str = Query(default="BTCUSDT", pattern="^[A-Z0-9]+$"),
    min_price: Decimal = Query(default=Decimal("60000"), gt=0),
    max_price: Decimal = Query(default=Decimal("90000"), gt=0),
    bin_size: Decimal = Query(default=Decimal("500"), gt=0),
) -> OrderBookRead:
    if min_price >= max_price:
        raise HTTPException(status_code=422, detail="min_price must be less than max_price")
    try:
        return OrderBookRead(**await get_order_book(symbol, min_price, max_price, bin_size))
    except Exception as error:
        raise HTTPException(status_code=502, detail="Binance order book is unavailable") from error

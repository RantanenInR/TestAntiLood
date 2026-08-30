import asyncio
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, ROUND_FLOOR

from app.exchanges.binance import BinanceClient, BinanceOrderBookLevel

_CACHE_TTL_SECONDS = 10
_order_book_cache: dict[str, tuple[datetime, dict[str, object]]] = {}
_order_book_lock = asyncio.Lock()


@dataclass(slots=True)
class AggregatedLevel:
    price_from: Decimal
    price_to: Decimal
    quantity: Decimal
    notional: Decimal


def aggregate_levels(
    levels: list[BinanceOrderBookLevel], min_price: Decimal, max_price: Decimal, bin_size: Decimal
) -> tuple[list[AggregatedLevel], list[AggregatedLevel]]:
    visible = [level for level in levels if min_price <= level.price <= max_price]
    bins: dict[Decimal, AggregatedLevel] = {}
    for level in visible:
        price_from = (level.price / bin_size).to_integral_value(rounding=ROUND_FLOOR) * bin_size
        bucket = bins.setdefault(
            price_from,
            AggregatedLevel(
                price_from=price_from,
                price_to=price_from + bin_size,
                quantity=Decimal("0"),
                notional=Decimal("0"),
            ),
        )
        bucket.quantity += level.quantity
        bucket.notional += level.price * level.quantity

    largest = sorted(visible, key=lambda level: level.price * level.quantity, reverse=True)[:15]
    return sorted(bins.values(), key=lambda bucket: bucket.price_from), largest


async def get_order_book(
    symbol: str, min_price: Decimal, max_price: Decimal, bin_size: Decimal
) -> dict[str, object]:
    from app.core.config import get_settings

    cache_key = f"{symbol}:{min_price}:{max_price}:{bin_size}"
    now = datetime.now(timezone.utc)
    cached = _order_book_cache.get(cache_key)
    if cached and (now - cached[0]).total_seconds() < _CACHE_TTL_SECONDS:
        return cached[1]

    async with _order_book_lock:
        cached = _order_book_cache.get(cache_key)
        if cached and (datetime.now(timezone.utc) - cached[0]).total_seconds() < _CACHE_TTL_SECONDS:
            return cached[1]

        client = BinanceClient(get_settings().binance_base_url)
        try:
            last_update_id, bid_levels, ask_levels = await client.fetch_order_book(symbol)
        finally:
            await client.close()

        bid_bins, largest_bids = aggregate_levels(bid_levels, min_price, max_price, bin_size)
        ask_bins, largest_asks = aggregate_levels(ask_levels, min_price, max_price, bin_size)

        def serialize(level: BinanceOrderBookLevel) -> dict[str, Decimal]:
            return {
                "price": level.price,
                "quantity": level.quantity,
                "notional": level.price * level.quantity,
            }

        def serialize_bin(bucket: AggregatedLevel) -> dict[str, Decimal]:
            return {
                "price_from": bucket.price_from,
                "price_to": bucket.price_to,
                "quantity": bucket.quantity,
                "notional": bucket.notional,
            }

        snapshot: dict[str, object] = {
            "exchange": client.name,
            "symbol": symbol,
            "current_price": (bid_levels[0].price + ask_levels[0].price) / Decimal("2"),
            "min_price": min_price,
            "max_price": max_price,
            "bin_size": bin_size,
            "last_update_id": last_update_id,
            "fetched_at": datetime.now(timezone.utc),
            "bid_order_count": len([level for level in bid_levels if min_price <= level.price <= max_price]),
            "ask_order_count": len([level for level in ask_levels if min_price <= level.price <= max_price]),
            "bids": [serialize_bin(bucket) for bucket in bid_bins],
            "asks": [serialize_bin(bucket) for bucket in ask_bins],
            "largest_bids": [serialize(level) for level in largest_bids],
            "largest_asks": [serialize(level) for level in largest_asks],
        }
        _order_book_cache[cache_key] = (datetime.now(timezone.utc), snapshot)
        return snapshot

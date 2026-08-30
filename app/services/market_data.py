import asyncio
import logging
from contextlib import suppress

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.db import SessionLocal
from app.exchanges.binance import BinanceClient
from app.models import MarketTick

logger = logging.getLogger(__name__)


class MarketDataCollector:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._exchange = BinanceClient(settings.binance_base_url)

    async def collect_once(self) -> int:
        saved = 0
        async with SessionLocal() as session:
            for symbol in self._settings.watched_symbols:
                try:
                    ticker = await self._exchange.fetch_ticker(symbol)
                    session.add(
                        MarketTick(
                            exchange=ticker.exchange,
                            symbol=ticker.symbol,
                            price=ticker.price,
                            quote_volume=ticker.quote_volume,
                        )
                    )
                    saved += 1
                except Exception:
                    logger.exception("Unable to collect %s from %s", symbol, self._exchange.name)
            await session.commit()
        return saved

    async def run_forever(self) -> None:
        try:
            while True:
                await self.collect_once()
                await asyncio.sleep(self._settings.poll_interval_seconds)
        except asyncio.CancelledError:
            raise
        finally:
            await self._exchange.close()


async def latest_ticks(session: AsyncSession, limit: int) -> list[MarketTick]:
    statement = select(MarketTick).order_by(MarketTick.recorded_at.desc(), MarketTick.id.desc()).limit(limit)
    return list((await session.scalars(statement)).all())

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.schemas import MarketTickRead
from app.services.market_data import latest_ticks

router = APIRouter(prefix="/api")
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/market-data/latest", response_model=list[MarketTickRead])
async def get_latest_market_data(
    session: SessionDep, limit: int = Query(default=50, ge=1, le=500)
) -> list[MarketTickRead]:
    return await latest_ticks(session, limit)

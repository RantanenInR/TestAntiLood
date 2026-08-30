from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+asyncpg://market_data:change-me@localhost:5432/market_data"
    binance_base_url: str = "https://api.binance.com"
    symbols: str = "BTCUSDT,ETHUSDT,SOLUSDT"
    poll_interval_seconds: int = 15

    @property
    def watched_symbols(self) -> list[str]:
        return [symbol.strip().upper() for symbol in self.symbols.split(",") if symbol.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

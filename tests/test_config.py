from app.core.config import Settings


def test_settings_parses_symbols() -> None:
    settings = Settings(symbols="btcusdt, ETHUSDT ,")
    assert settings.watched_symbols == ["BTCUSDT", "ETHUSDT"]

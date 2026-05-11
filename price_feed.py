import requests


BINANCE_PRICE_URL = "https://api.binance.com/api/v3/ticker/price"


def get_price(ticker: str) -> float:
    response = requests.get(BINANCE_PRICE_URL, params={"symbol": ticker}, timeout=10)
    response.raise_for_status()

    data = response.json()

    if "price" not in data:
        raise ValueError(f"Unexpected response for ticker {ticker}: {data}")

    return float(data["price"])


def get_prices(tickers: list[str]) -> dict[str, float]:
    prices = {}

    for ticker in tickers:
        prices[ticker] = get_price(ticker)

    return prices
import requests
import os

def fetch_crypto_price_coingecko(symbol):
    mapping = {
        "BTC": "bitcoin",
        "ETH": "ethereum",
        "LTC": "litecoin",
        "DOGE": "dogecoin",
    }
    cg_id = mapping.get(symbol.upper(), symbol.lower())
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": cg_id, "vs_currencies": "usd"}
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    if cg_id in data and "usd" in data[cg_id]:
        return float(data[cg_id]["usd"])
    raise ValueError("Price not found for symbol: " + symbol)

def fetch_stock_price_alpha_vantage(symbol):
    key = os.getenv("ALPHAVANTAGE_KEY")
    if not key:
        raise RuntimeError("Set ALPHAVANTAGE_KEY environment variable to use Alpha Vantage.")
    url = "https://www.alphavantage.co/query"
    params = {"function": "GLOBAL_QUOTE", "symbol": symbol, "apikey": key}
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    j = r.json()
    quote = j.get("Global Quote") or {}
    price_str = quote.get("05. price")
    if not price_str:
        raise ValueError("AlphaVantage did not return price for " + symbol)
    return float(price_str)

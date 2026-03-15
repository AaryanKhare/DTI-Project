import yfinance as yf
import pandas as pd

def get_stock_data(symbol):
    ticker = yf.Ticker(symbol)

    hist = ticker.history(period="1y")
    info = ticker.info

    current_price = ticker.fast_info["lastPrice"]

    return {
        "price": current_price,
        "pe": info.get("trailingPE"),
        "pb": info.get("priceToBook"),
        "eps": info.get("trailingEps"),
        "market_cap": info.get("marketCap"),
        "history": hist
    }
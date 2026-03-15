import pandas as pd
import requests
from rapidfuzz import process, fuzz

NSE_STOCK_LIST = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"


def load_nse_stocks():
    df = pd.read_csv(NSE_STOCK_LIST)
    return df


def search_stock(query):

    df = load_nse_stocks()

    names = df["NAME OF COMPANY"].tolist()
    symbols = df["SYMBOL"].tolist()

    combined = names + symbols

    matches = process.extract(
        query,
        combined,
        scorer=fuzz.WRatio,
        limit=5
    )

    results = []

    for match in matches:

        value = match[0]

        if value in symbols:

            row = df[df["SYMBOL"] == value].iloc[0]

        else:

            row = df[df["NAME OF COMPANY"] == value].iloc[0]

        results.append({
            "name": row["NAME OF COMPANY"],
            "symbol": row["SYMBOL"] + ".NS"
        })

    return results
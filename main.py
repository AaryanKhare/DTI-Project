import time

from data_fetcher import get_stock_data
from valuation_model import ValuationModel
from news_fetcher import get_news
from stock_search import search_stock


def select_stock():

    query = input("\nSearch stock (name or symbol): ").strip()

    results = search_stock(query)

    if not results:
        print("No matching stocks found.")
        return None

    print("\nPossible Matches:\n")

    for i, r in enumerate(results):
        print(f"{i+1}. {r['name']} ({r['symbol']})")

    try:
        choice = int(input("\nSelect stock number: "))
        symbol = results[choice - 1]["symbol"]
        return symbol

    except:
        print("Invalid selection.")
        return None


def display_stock_info(symbol, model):

    try:

        data = get_stock_data(symbol)

        if not data:
            print("Failed to fetch stock data.")
            return

        price = data.get("price")
        pe = data.get("pe")
        pb = data.get("pb")
        hist = data.get("history")

        print("\n======================================")
        print("Stock:", symbol)
        print("Current Price:", price)
        print("PE Ratio:", pe)
        print("PB Ratio:", pb)

        valuation = model.predict(hist)

        print("AI Valuation:", valuation)

        news = get_news(symbol)

        print("\nLatest News:\n")

        if not news:
            print("No news available")

        else:

            for n in news:

                if isinstance(n, dict):

                    title = n.get("title", "No title")
                    publisher = n.get("publisher", "Unknown")
                    link = n.get("link", "")

                    print("-", title)
                    print("  Source:", publisher)
                    print("  Link:", link)
                    print()

                else:
                    print("-", n)

        print("======================================\n")

    except Exception as e:
        print("Error:", e)


def main():

    symbol = select_stock()

    if symbol is None:
        return

    print("\nSelected Stock:", symbol)

    update_interval = 30

    model = ValuationModel()

    print("\nTraining AI model (first run only)...")

    data = get_stock_data(symbol)

    if data and data.get("history") is not None:
        model.train(data["history"])

    print("Model ready.\n")

    print("Updating every", update_interval, "seconds...\n")

    while True:

        display_stock_info(symbol, model)

        print("Next update in", update_interval, "seconds...\n")

        time.sleep(update_interval)


if __name__ == "__main__":
    main()
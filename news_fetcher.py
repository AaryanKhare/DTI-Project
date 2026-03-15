import yfinance as yf

def get_news(symbol):

    ticker = yf.Ticker(symbol)

    news = ticker.news
    headlines = []

    if not news:
        return []

    for n in news[:5]:

        title = None
        publisher = None
        link = None

        if "title" in n:
            title = n.get("title")
            publisher = n.get("publisher")
            link = n.get("link")

        elif "content" in n:
            title = n["content"].get("title")
            publisher = n["content"].get("provider")
            link = n["content"].get("canonicalUrl", {}).get("url")

        headlines.append({
            "title": title,
            "publisher": publisher,
            "link": link
        })

    return headlines
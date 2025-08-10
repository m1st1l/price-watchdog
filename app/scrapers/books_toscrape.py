import httpx
from bs4 import BeautifulSoup

class BooksToScrape:
    site = "books.toscrape.com"

    async def fetch(self, url: str):
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url, follow_redirects=True)
        if r.status_code != 200:
            return None
        soup = BeautifulSoup(r.text, "html.parser")
        title = soup.select_one(".product_main h1")
        price = soup.select_one(".product_main .price_color")
        if not (title and price):
            return None
        raw = price.text.strip().lstrip("£")
        return {"title": title.text.strip(), "price_gbp": float(raw), "url": url, "currency": "GBP"}

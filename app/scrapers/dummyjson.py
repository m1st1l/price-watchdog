import httpx

class DummyJSON:
    site = "dummyjson.com"

    async def fetch(self, url: str):
        # ожидаем URL вида https://dummyjson.com/products/1
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url, follow_redirects=True)
        if r.status_code != 200:
            return None
        data = r.json()
        # API может отдавать объект продукта напрямую или {"id":..,"title":..}
        title = data.get("title") or data.get("name")
        price = data.get("price")
        if title is None or price is None:
            return None
        return {"title": str(title), "price_gbp": float(price), "url": url, "currency": "USD"}

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from urllib.parse import urlparse
from sqlalchemy.ext.asyncio import AsyncSession

from .db import get_session
from .crud import get_or_create_product, list_products, get_history
from .scrapers.registry import SCRAPERS
from .scrapers import loaders  # noqa: F401  # side-effect: fills SCRAPERS

router = APIRouter()

class ProductIn(BaseModel):
    url: str

@router.get("/scrape")
async def scrape(url: str = Query(..., description="Product URL")):
    host = urlparse(url).netloc
    scraper = SCRAPERS.get(host)
    if not scraper:
        raise HTTPException(400, f"Unsupported host: {host}. Supported: {', '.join(SCRAPERS)}")
    data = await scraper.fetch(url)
    if not data:
        raise HTTPException(502, "Failed to fetch product")
    return data

@router.post("/products")
async def add_product(payload: ProductIn, session: AsyncSession = Depends(get_session)):
    host = urlparse(payload.url).netloc
    scraper = SCRAPERS.get(host)
    if not scraper:
        raise HTTPException(400, f"Unsupported host: {host}. Supported: {', '.join(SCRAPERS)}")
    data = await scraper.fetch(payload.url)
    if not data:
        raise HTTPException(400, "Could not fetch product")
    p = await get_or_create_product(session, site=host, url=payload.url, title=data["title"], currency=data.get("currency","GBP"))
    await session.commit()
    return {"id": p.id, "title": p.title, "url": p.url}

@router.get("/products")
async def products(session: AsyncSession = Depends(get_session)):
    prods = await list_products(session)
    return [{"id": p.id, "site": p.site, "title": p.title, "url": p.url, "currency": p.currency} for p in prods]

@router.get("/history/{product_id}")
async def history(product_id: int, session: AsyncSession = Depends(get_session)):
    h = await get_history(session, product_id)
    return [{"price": i.price, "created_at": i.created_at} for i in h]

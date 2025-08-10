from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.ext.asyncio import AsyncSession
from urllib.parse import urlparse
from sqlalchemy import select

from .db import AsyncSessionLocal
from .crud import get_or_create_product, add_price_point
from .settings import settings
from .models import Product
from .scrapers.registry import SCRAPERS
from .scrapers import loaders  # side-effect to fill SCRAPERS

async def run_batch(session: AsyncSession):
    res = await session.execute(select(Product))
    for p in res.scalars().all():
        host = urlparse(p.url).netloc
        scraper = SCRAPERS.get(host)
        if not scraper:
            continue
        data = await scraper.fetch(p.url)
        if not data:
            continue
        await get_or_create_product(session, site=host, url=p.url, title=data["title"], currency=data.get("currency","GBP"))
        price = float(data.get("price_gbp") or data.get("price") or 0.0)
        if price:
            await add_price_point(session, product_id=p.id, price=price)
    await session.commit()

async def scrape_once():
    async with AsyncSessionLocal() as s:
        await run_batch(s)

def start_scheduler():
    sched = AsyncIOScheduler()
    sched.add_job(scrape_once, "interval", seconds=settings.SCRAPE_INTERVAL_SECONDS, id="scrape")
    sched.start()
    return sched

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Product, PriceHistory

async def get_or_create_product(session: AsyncSession, *, site: str, url: str, title: str, currency: str):
    res = await session.execute(select(Product).where(Product.url == url))
    obj = res.scalar_one_or_none()
    if obj:
        return obj
    obj = Product(site=site, url=url, title=title, currency=currency)
    session.add(obj)
    await session.flush()
    return obj

async def add_price_point(session: AsyncSession, product_id: int, price: float):
    ph = PriceHistory(product_id=product_id, price=price)
    session.add(ph)
    await session.flush()
    return ph

async def list_products(session: AsyncSession):
    res = await session.execute(select(Product))
    return res.scalars().all()

async def get_history(session: AsyncSession, product_id: int, limit: int = 100):
    res = await session.execute(
        select(PriceHistory).where(PriceHistory.product_id == product_id).order_by(PriceHistory.id.desc()).limit(limit)
    )
    rows = list(res.scalars().all())
    return list(reversed(rows))

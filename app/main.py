from fastapi import FastAPI
from .api import router
from .db import engine, Base
from .scheduler import start_scheduler

app = FastAPI(title="Price Watchdog (MVP)")
app.include_router(router, prefix="/api")

@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    start_scheduler()

@app.get("/health")
def health():
    return {"ok": True}

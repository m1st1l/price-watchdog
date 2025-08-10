import asyncio
from app.scheduler import scrape_once

if __name__ == "__main__":
    asyncio.run(scrape_once())

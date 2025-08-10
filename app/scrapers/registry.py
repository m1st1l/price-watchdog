from typing import Protocol, Optional, Dict

class Scraper(Protocol):
    site: str
    async def fetch(self, url: str) -> Optional[dict]: ...

SCRAPERS: Dict[str, Scraper] = {}

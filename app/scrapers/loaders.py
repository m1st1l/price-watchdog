from .registry import SCRAPERS
from .books_toscrape import BooksToScrape
from .dummyjson import DummyJSON

# инициализация доступных скрейперов
SCRAPERS.clear()
for s in (BooksToScrape(), DummyJSON()):
    SCRAPERS[s.site] = s

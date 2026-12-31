from dataclasses import dataclass
from datetime import date, datetime

from ppi_client.ppi import PPI

MARKET = "BYMA"
SETTLEMENT = "A-24HS"

# PPI quotes these per 100 nominal; we report the price of 1 nominal
PER_100_TYPES = {"BONOS", "LETRAS", "ON"}


@dataclass
class Quote:
    date: date | None
    price: float
    buy_price: float
    sell_price: float


class PPIBroker:
    def __init__(self, public_key: str, private_key: str, sandbox: bool = False):
        self.public_key = public_key
        self.private_key = private_key
        self.client = PPI(sandbox=sandbox)

    def login(self):
        self.client.account.login_api(self.public_key, self.private_key)

    def _get_instrument_type(self, ticker: str) -> str | None:
        # The search also returns partial matches, so keep only the exact ticker
        instruments = self.client.marketdata.search_instrument(ticker, "", MARKET, "")

        return next((item["type"] for item in instruments if item["ticker"] == ticker), None)

    def get_quote(self, ticker: str) -> Quote | None:
        """Returns the quote for `ticker`, or None if PPI does not list it"""

        instrument_type = self._get_instrument_type(ticker)

        if instrument_type is None:
            return None

        current = self.client.marketdata.current(ticker, instrument_type, SETTLEMENT)
        book = self.client.marketdata.book(ticker, instrument_type, SETTLEMENT)
        divisor = 100 if instrument_type in PER_100_TYPES else 1
        price = current["price"]

        def best_price(orders: list[dict]) -> float:
            # The book is empty when the market is closed: use the last price instead
            if not orders:
                return price

            return min(orders, key=lambda order: order["position"])["price"]

        return Quote(
            date=datetime.fromisoformat(current["date"]).date(),
            price=price / divisor,
            buy_price=best_price(book["bids"]) / divisor,
            sell_price=best_price(book["offers"]) / divisor,
        )

from dataclasses import dataclass
from datetime import date, datetime

from ppi_client.models.estimate_bonds import EstimateBonds
from ppi_client.ppi import PPI

MARKET = "BYMA"
SETTLEMENT = "A-24HS"

# PPI quotes these per 100 nominal; we report the price of 1 nominal
PER_100_TYPES = {"BONOS", "LETRAS", "ON"}

# Sovereign bonds and corporate bonds, the ones we report cash flows for
CASH_FLOW_TYPES = {"BONOS", "ON"}


@dataclass
class Quote:
    date: date | None
    price: float
    buy_price: float
    sell_price: float


@dataclass
class CashFlow:
    """A future payment, per 1 nominal"""

    date: date
    residual: float  # Fraction of the principal outstanding before this payment
    rent: float
    amortization: float
    total: float
    currency: str


class PPIBroker:
    def __init__(self, public_key: str, private_key: str, sandbox: bool = False):
        self.public_key = public_key
        self.private_key = private_key
        self.client = PPI(sandbox=sandbox)
        self._instrument_types: dict[str, str | None] = {}

    def login(self):
        self.client.account.login_api(self.public_key, self.private_key)

    def _get_instrument_type(self, ticker: str) -> str | None:
        if ticker not in self._instrument_types:
            # The search also returns partial matches, so keep only the exact ticker
            instruments = self.client.marketdata.search_instrument(ticker, "", MARKET, "")
            self._instrument_types[ticker] = next(
                (item["type"] for item in instruments if item["ticker"] == ticker), None
            )

        return self._instrument_types[ticker]

    def has_cash_flows(self, ticker: str) -> bool:
        return self._get_instrument_type(ticker) in CASH_FLOW_TYPES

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

    def get_cash_flows(self, ticker: str) -> list[CashFlow]:
        """Returns the future payments of the bond or ON `ticker`"""

        instrument_type = self._get_instrument_type(ticker)
        current = self.client.marketdata.current(ticker, instrument_type, SETTLEMENT)

        # The calculator requires a price, but the schedule does not depend on it.
        # Asking for 100 nominals gives amounts that are easy to scale.
        parameters = EstimateBonds(ticker, datetime.now(), "PAPELES", current["price"], quantity=100)
        estimate = self.client.marketdata.estimate_bonds(parameters)

        return [
            CashFlow(
                date=datetime.fromisoformat(flow["cuttingDate"]).date(),
                residual=flow["residualValue"],
                rent=flow["rent"] / 100,
                amortization=flow["amortization"] / 100,
                total=flow["total"] / 100,
                currency=estimate["currency"],
            )
            for flow in estimate["flows"]
        ]

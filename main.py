import argparse
import json
import os
from datetime import date

import dotenv
import pyexcel

from brokers.ppi import PPIBroker

dotenv.load_dotenv()


PPI_PUBLIC_KEY = os.environ["PPI_PUBLIC_KEY"]
PPI_PRIVATE_KEY = os.environ["PPI_PRIVATE_KEY"]
PPI_SANDBOX = os.environ.get("PPI_SANDBOX", "false").lower() == "true"

QUOTES_FILE = "quotes.json"


def read_quotes(path: str) -> dict[str, float | None]:
    """Returns the quantity held of each ticker, or None if the file does not give one"""

    with open(path) as quotes_file:
        entries = json.load(quotes_file)

    quotes = {}

    for entry in entries:
        if isinstance(entry, str):
            quotes[entry] = None
        else:
            quotes[entry["ticker"]] = entry.get("quantity")

    return quotes


def get_quotes(broker: PPIBroker, quotes: list[str]):
    data: list[list[str | date | float]] = [["Ticker", "Fecha", "Valor", "Compra", "Venta"]]

    for ticker in quotes:
        quote = broker.get_quote(ticker)

        if quote is None:
            # Keep a row for tickers that are not listed, so the sheet layout does not change
            print(f"Ticker {ticker} not found in PPI, using price 1")
            data.append([ticker, "", 1.0, 1.0, 1.0])
            continue

        print(f"Found ticker {ticker} in PPI with current price {quote.price}")
        data.append([ticker, quote.date or "", quote.price, quote.buy_price, quote.sell_price])

    return data


def get_cash_flows(broker: PPIBroker, quotes: dict[str, float | None]):
    rows = []

    for ticker, quantity in quotes.items():
        if not broker.has_cash_flows(ticker):
            continue

        if quantity is None:
            print(f"No quantity for {ticker}, skipping its cash flows")
            continue

        print(f"Getting cash flows for {ticker}")

        for flow in broker.get_cash_flows(ticker):
            total = flow.total * quantity
            rows.append(
                [
                    ticker,
                    flow.date,
                    flow.residual,
                    flow.rent * quantity,
                    flow.amortization * quantity,
                    (flow.rent + flow.amortization) * quantity,
                    total,
                    flow.currency,
                ]
            )

    header = ["Especie", "Fecha", "Residual", "Renta", "Amortizacion", "Renta/Amortizacion", "Total", "Moneda"]

    return [header, *sorted(rows, key=lambda row: (row[1], row[0]))]


def main(excel_file: str, include_flows: bool = False):
    print(f"Reading quotes from file {QUOTES_FILE}")
    quotes = read_quotes(QUOTES_FILE)

    broker = PPIBroker(PPI_PUBLIC_KEY, PPI_PRIVATE_KEY, sandbox=PPI_SANDBOX)
    broker.login()

    book_dict = {"Titulos": get_quotes(broker, list(quotes))}

    if include_flows:
        book_dict["Flujos"] = get_cash_flows(broker, quotes)

    pyexcel.save_book_as(dest_file_name=excel_file, bookdict=book_dict)


def parse_args():
    parser = argparse.ArgumentParser(description="Exports stock and bond quotes from PPI to a spreadsheet")
    parser.add_argument("output_file", help="path of the spreadsheet to write")
    parser.add_argument("--flows", action="store_true", help="also write the Flujos sheet with the cash flows")

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    main(args.output_file, include_flows=args.flows)

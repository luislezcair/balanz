import json
import os
import sys
from datetime import date

import dotenv
import pyexcel

from brokers.ppi import PPIBroker

dotenv.load_dotenv()


PPI_PUBLIC_KEY = os.environ["PPI_PUBLIC_KEY"]
PPI_PRIVATE_KEY = os.environ["PPI_PRIVATE_KEY"]
PPI_SANDBOX = os.environ.get("PPI_SANDBOX", "false").lower() == "true"

QUOTES_FILE = "quotes.json"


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


def main(excel_file: str):
    print(f"Reading quotes from file {QUOTES_FILE}")
    with open(QUOTES_FILE) as quotes_file:
        quotes = json.loads(quotes_file.read())

    broker = PPIBroker(PPI_PUBLIC_KEY, PPI_PRIVATE_KEY, sandbox=PPI_SANDBOX)
    broker.login()

    book_dict = {"Titulos": get_quotes(broker, quotes)}

    pyexcel.save_book_as(dest_file_name=excel_file, bookdict=book_dict)


if __name__ == "__main__":
    main(sys.argv[1])

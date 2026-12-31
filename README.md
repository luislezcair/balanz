# PPI

Quotes come from the [PPI (Portfolio Personal Inversiones) API](https://itatppi.github.io/ppi-official-api-docs/). Activate the API service in your PPI account (Gestiones tab) to get your keys, then define the following env vars:

```env
PPI_PUBLIC_KEY=<your PPI public key>
PPI_PRIVATE_KEY=<your PPI private key>
# Optional: set to true to use the sandbox environment with sandbox keys
PPI_SANDBOX=false
```

Prices are for 24 hour settlement. Bonds, ONs and LETRAS are reported per 1 nominal (PPI quotes them per 100). A ticker that PPI does not list gets a price of 1.

> **Balanz is deprecated.** Balanz now uses Cloudflare to filter automated requests, so the integration stopped working. Quotes now come from PPI, which provides an official API. `brokers/balanz.py` is kept for reference only: the script no longer uses it.

## Your quotes file

The script reads your tickers from `quotes.json`, which is not tracked by git because it holds your positions. Create your own from the example, then edit it:

```sh
cp quotes.example.json quotes.json
```

Each entry is either a ticker, or a ticker with the quantity you hold:

```json
[
    "AAPL",
    {"ticker": "AL35", "quantity": 1500}
]
```

`quantity` is the total number of nominals you hold, adding up all your brokers. It is only used for the cash flows of bonds and ONs: without it they get a price but no cash flows. Count each holding once: AL30, AL30D and AL30C are the same bond.

## Output

The script writes an ODS file (OpenOffice spreadsheet) that you can link to or open in Excel, with these sheets:

- `Titulos`: date, last, buy and sell price of every ticker.
- `Flujos` (only with `--flows`): future payments of your bonds and ONs, sorted by date. Amounts are for your quantity, and `Residual` is the fraction of the principal outstanding before each payment.

### Installation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then install the project dependencies (this creates the `.venv` virtualenv for you):

```sh
uv sync
```

Run the script. You need to pass the path to the output file as a parameter to the script:

```sh
uv run main.py output.ods
```

The cash flows are not retrieved by default. Add `--flows` to also write the `Flujos` sheet:

```sh
uv run main.py output.ods --flows
```

### Development

Lint and format the code with [ruff](https://docs.astral.sh/ruff/):

```sh
uv run ruff check --fix
uv run ruff format
```

Use `uv add <package>` to add a dependency.

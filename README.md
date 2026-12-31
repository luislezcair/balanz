# PPI

Quotes come from the [PPI (Portfolio Personal Inversiones) API](https://itatppi.github.io/ppi-official-api-docs/). Activate the API service in your PPI account (Gestiones tab) to get your keys, then define the following env vars:

```env
PPI_PUBLIC_KEY=<your PPI public key>
PPI_PRIVATE_KEY=<your PPI private key>
# Optional: set to true to use the sandbox environment with sandbox keys
PPI_SANDBOX=false
```

Prices are for 24 hour settlement. Bonds, ONs and LETRAS are reported per 1 nominal (PPI quotes them per 100). A ticker that PPI does not list gets a price of 1.

`brokers/balanz.py` is kept for reference, but it is no longer used.

The script will read the quotes from the `quotes.json` file and write to an output file in ODS format (OpenOffice spreadsheet) that you can link to or open in Excel. You should add/remove the stocks/bonds/CEDEARS or whatever you want the prices for in this file. Just the ticker, one per line in JSON format.


### Installation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then install the project dependencies (this creates the `.venv` virtualenv for you):

```sh
uv sync
```

Run the script. You need to pass the path to the output file as a parameter to the script:

```sh
uv run main.py output.ods
```

### Development

Lint and format the code with [ruff](https://docs.astral.sh/ruff/):

```sh
uv run ruff check --fix
uv run ruff format
```

Use `uv add <package>` to add a dependency.

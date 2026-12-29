# Balanz

Define the following env vars:

```env
BALANZ_USER=<your balanz user name>
BALANZ_PASSWORD=<your balanz password>
BALANZ_ACCOUNT_ID=<your balanz account id>
```

To get your account ID you can check the DevTools from your browser and find a call to this endpoint

`https://clientes.balanz.com/api/v1/estadodecuenta/<account_id>?Fecha=20231115&ta=1&idMoneda=1`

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

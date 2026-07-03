# Trading Bot — Binance Futures Testnet (USDT-M)

A small CLI application that places Market, Limit, and Stop-Limit orders on the
Binance Futures Testnet, with input validation, structured logging, and error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance client wrapper (API layer)
    orders.py           # order placement logic
    validators.py        # CLI input validation
    logging_config.py    # logging setup (console + logs/trading_bot.log)
  cli.py                 # CLI entry point
  requirements.txt
  .env.example
  README.md
```

## Setup

1. **Register a Binance Futures Testnet account** at https://testnet.binancefuture.com
   and generate an API key + secret from the testnet dashboard.

2. **Create a virtual environment and install dependencies:**

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   pip install -r requirements.txt
   ```

3. **Configure credentials.** Copy `.env.example` to `.env` and fill in your
   testnet API key/secret:

   ```bash
   copy .env.example .env
   ```

   ```
   BINANCE_API_KEY=your_testnet_api_key_here
   BINANCE_API_SECRET=your_testnet_api_secret_here
   ```

   `.env` is git-ignored — never commit real API credentials.

## How to Run

**Market order (BUY):**

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Limit order (SELL):**

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
```

**Stop-Limit order (bonus, BUY):** triggers at `--stop-price`, then fills as a limit order at `--price`.

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.01 --price 60000 --stop-price 59500
```

Each run prints an order request summary, the order response (`orderId`, `status`,
`executedQty`, `avgPrice` when available), and a success/failure message. Every
request, response, and error is also written to `logs/trading_bot.log`.

## Assumptions

- Symbols are USDT-M perpetual futures pairs available on the testnet (e.g. `BTCUSDT`).
- `LIMIT` and `STOP` orders use `timeInForce=GTC`.
- `STOP` is implemented as a stop-limit order (Binance Futures `STOP` type: triggers
  at `stopPrice`, executes as a limit order at `price`) — the bonus third order type.
- Quantity/price precision follows the exchange's symbol filters; testnet orders
  that violate `LOT_SIZE`/`PRICE_FILTER` will be rejected by the API and logged as errors.
- No real funds are involved — this only targets the Futures **Testnet** base URL.

## Error Handling

- CLI input (symbol, side, type, quantity, price, stop price) is validated before
  any network call; invalid input fails fast with a clear message and is logged.
- Binance API errors (rejected orders, auth failures) and network failures are
  caught, logged with the underlying reason, and reported to the user without a stack trace.

#!/usr/bin/env python
"""CLI entry point for the Binance Futures Testnet trading bot."""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceFuturesTestnetClient
from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Place Market / Limit / Stop-Limit orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", dest="order_type", required=True, help="MARKET, LIMIT, or STOP")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None, help="Required for LIMIT and STOP orders")
    parser.add_argument(
        "--stop-price", dest="stop_price", type=float, default=None, help="Required for STOP orders (trigger price)"
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    load_dotenv()
    logger = setup_logging()

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        print("ERROR: set BINANCE_API_KEY and BINANCE_API_SECRET in a .env file (see .env.example).")
        return 1

    args = parse_args(argv)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(order_type, args.price)
        stop_price = validate_stop_price(order_type, args.stop_price)
    except ValidationError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"Invalid input: {exc}")
        return 1

    print("Order request summary:")
    print(f"  Symbol:     {symbol}")
    print(f"  Side:       {side}")
    print(f"  Type:       {order_type}")
    print(f"  Quantity:   {quantity}")
    if price is not None:
        print(f"  Price:      {price}")
    if stop_price is not None:
        print(f"  Stop Price: {stop_price}")

    client = BinanceFuturesTestnetClient(api_key, api_secret)

    try:
        response = place_order(client, symbol, side, order_type, quantity, price, stop_price)
    except Exception as exc:
        print(f"\nFAILED: order was not placed. Reason: {exc}")
        return 1

    # Conditional order types (e.g. STOP) are routed to Binance's algo-order
    # endpoint, which returns algoId/algoStatus/triggerPrice instead of the
    # regular orderId/status/executedQty fields.
    order_id = response.get("orderId", response.get("algoId"))
    status = response.get("status", response.get("algoStatus"))
    executed_qty = response.get("executedQty")

    print("\nOrder response:")
    print(f"  Order ID:      {order_id}")
    print(f"  Status:        {status}")
    if executed_qty is not None:
        print(f"  Executed Qty:  {executed_qty}")
    if response.get("triggerPrice") is not None:
        print(f"  Trigger Price: {response.get('triggerPrice')}")
    if response.get("avgPrice") is not None:
        print(f"  Avg Price:     {response.get('avgPrice')}")
    print("\nSUCCESS: order placed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

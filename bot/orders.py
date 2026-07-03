import logging

from .client import BinanceFuturesTestnetClient

logger = logging.getLogger("trading_bot")


def build_order_params(symbol, side, order_type, quantity, price=None, stop_price=None) -> dict:
    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }
    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"
    elif order_type == "STOP":
        # Binance Futures STOP is a stop-limit order: triggers at stopPrice, fills at price.
        params["price"] = price
        params["stopPrice"] = stop_price
        params["timeInForce"] = "GTC"
    return params


def place_order(
    client: BinanceFuturesTestnetClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None,
) -> dict:
    params = build_order_params(symbol, side, order_type, quantity, price, stop_price)
    logger.info(
        "Order request summary: symbol=%s side=%s type=%s quantity=%s price=%s stop_price=%s",
        symbol,
        side,
        order_type,
        quantity,
        price,
        stop_price,
    )
    return client.create_order(**params)

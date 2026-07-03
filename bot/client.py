import logging

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException, BinanceRequestException

logger = logging.getLogger("trading_bot")


class BinanceFuturesTestnetClient:
    """Thin wrapper around python-binance's Client, pinned to the Futures Testnet."""

    def __init__(self, api_key: str, api_secret: str):
        self._client = Client(api_key, api_secret, testnet=True)

    def create_order(self, **params) -> dict:
        logger.info("Sending order request: %s", params)
        try:
            response = self._client.futures_create_order(**params)
        except (BinanceAPIException, BinanceOrderException, BinanceRequestException) as exc:
            logger.error("Binance API rejected the order: %s", exc)
            raise
        except Exception as exc:
            logger.error("Unexpected error while placing order: %s", exc)
            raise
        logger.info("Received order response: %s", response)
        return response

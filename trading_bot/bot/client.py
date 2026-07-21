"""
Thin wrapper around python-binance's Client, pinned to the Binance
Futures (USDT-M) Testnet.

Keeping this as its own layer means the CLI never talks to the Binance
SDK directly -- it only calls methods on BasicBot, which makes it easy
to mock in tests or swap out the underlying HTTP client later.
"""

import logging
import os

from binance import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException, BinanceRequestException

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"

logger = logging.getLogger("trading_bot")


class BotAPIError(Exception):
    """Raised when the Binance API rejects a request or a network error occurs."""


class BasicBot:
    """
    A simplified trading bot for Binance Futures (USDT-M) Testnet.

    Handles authentication and exposes order-placement methods used by
    the CLI layer. All requests/responses/errors are logged.
    """

    def __init__(self, api_key: str = None, api_secret: str = None, testnet: bool = True):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise BotAPIError(
                "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "as environment variables (or in a .env file)."
            )

        self.client = Client(self.api_key, self.api_secret, testnet=testnet)
        if testnet:
            # python-binance's testnet flag already points spot endpoints at
            # testnet, but the futures endpoint needs to be set explicitly.
            self.client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"

        logger.debug("BasicBot initialized (testnet=%s)", testnet)

    def get_account_balance(self):
        """Fetch USDT-M futures account balance. Useful for a sanity check."""
        logger.debug("REQUEST | get_account_balance")
        try:
            balances = self.client.futures_account_balance()
            logger.debug("RESPONSE | get_account_balance | %s", balances)
            return balances
        except (BinanceAPIException, BinanceOrderException, BinanceRequestException) as exc:
            logger.error("API ERROR | get_account_balance | %s", exc)
            raise BotAPIError(str(exc)) from exc
        except Exception as exc:  # network failures, timeouts, etc.
            logger.error("NETWORK ERROR | get_account_balance | %s", exc)
            raise BotAPIError(f"Network error while fetching balance: {exc}") from exc

    def place_order(self, **params) -> dict:
        """
        Submit an order to the Binance Futures Testnet.

        params are passed straight through to client.futures_create_order,
        e.g. symbol, side, type, quantity, price, timeInForce, stopPrice.
        """
        logger.info("REQUEST | futures_create_order | %s", params)
        try:
            response = self.client.futures_create_order(**params)
            logger.info("RESPONSE | futures_create_order | %s", response)
            return response
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("API ERROR | futures_create_order | %s", exc)
            raise BotAPIError(f"Binance API rejected the order: {exc}") from exc
        except BinanceRequestException as exc:
            logger.error("REQUEST ERROR | futures_create_order | %s", exc)
            raise BotAPIError(f"Malformed request: {exc}") from exc
        except Exception as exc:  # connection errors, timeouts, DNS failures...
            logger.error("NETWORK ERROR | futures_create_order | %s", exc)
            raise BotAPIError(f"Network error while placing order: {exc}") from exc

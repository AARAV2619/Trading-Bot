"""
Order placement logic.

Translates validated CLI input into Binance Futures API calls via
BasicBot, and normalizes the response into a small summary dict that
the CLI layer prints to the user.
"""

import logging

from .client import BasicBot, BotAPIError

logger = logging.getLogger("trading_bot")


def build_order_params(symbol: str, side: str, order_type: str, quantity: float,
                        price: float = None, stop_price: float = None) -> dict:
    """Build the kwargs dict for BasicBot.place_order based on order type."""
    params = {
        "symbol": symbol,
        "side": side,
        "quantity": quantity,
    }

    if order_type == "MARKET":
        params["type"] = "MARKET"

    elif order_type == "LIMIT":
        params["type"] = "LIMIT"
        params["price"] = price
        params["timeInForce"] = "GTC"  # Good-Till-Cancelled

    elif order_type == "STOP-LIMIT":
        # Binance Futures uses order type STOP for a stop-limit order.
        params["type"] = "STOP"
        params["price"] = price
        params["stopPrice"] = stop_price
        params["timeInForce"] = "GTC"

    else:
        raise ValueError(f"Unsupported order type: {order_type}")

    return params


def place_order(bot: BasicBot, symbol: str, side: str, order_type: str,
                 quantity: float, price: float = None, stop_price: float = None) -> dict:
    """
    Place an order and return a normalized summary dict:
        {orderId, status, executedQty, avgPrice, raw}
    Raises BotAPIError on failure (already logged by the client layer).
    """
    params = build_order_params(symbol, side, order_type, quantity, price, stop_price)

    logger.info(
        "ORDER REQUEST | symbol=%s side=%s type=%s qty=%s price=%s stopPrice=%s",
        symbol, side, order_type, quantity, price, stop_price,
    )

    response = bot.place_order(**params)

    summary = {
        "orderId": response.get("orderId"),
        "status": response.get("status"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice"),
        "raw": response,
    }
    return summary

"""
Command-line entry point for the trading bot.

Usage:
    python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
    python -m bot.cli --symbol BTCUSDT --side BUY --type STOP-LIMIT --quantity 0.01 \
        --price 61000 --stop-price 60900

Run with -h / --help for the full list of options.
"""

import argparse
import sys

from dotenv import load_dotenv

from .client import BasicBot, BotAPIError
from .logging_config import setup_logging
from .orders import place_order
from .validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place Market / Limit / Stop-Limit orders on Binance Futures (USDT-M) Testnet.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"],
                         help="Order side")
    parser.add_argument("--type", required=True, dest="order_type",
                         choices=["MARKET", "LIMIT", "STOP-LIMIT", "market", "limit", "stop-limit"],
                         help="Order type")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None,
                         help="Order price (required for LIMIT and STOP-LIMIT)")
    parser.add_argument("--stop-price", type=float, default=None, dest="stop_price",
                         help="Trigger price (required for STOP-LIMIT)")
    parser.add_argument("-v", "--verbose", action="store_true",
                         help="Show DEBUG-level logs on the console")
    return parser


def print_summary(symbol, side, order_type, quantity, price, stop_price):
    print("\n=== Order Request Summary ===")
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Type        : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price is not None:
        print(f"  Price       : {price}")
    if stop_price is not None:
        print(f"  Stop Price  : {stop_price}")
    print("==============================\n")


def print_result(summary: dict):
    print("=== Order Response ===")
    print(f"  Order ID     : {summary.get('orderId')}")
    print(f"  Status       : {summary.get('status')}")
    print(f"  Executed Qty : {summary.get('executedQty')}")
    print(f"  Avg Price    : {summary.get('avgPrice')}")
    print("=======================\n")
    print("SUCCESS: order placed on Binance Futures Testnet.")


def main(argv=None) -> int:
    load_dotenv()  # picks up BINANCE_API_KEY / BINANCE_API_SECRET from a .env file if present

    parser = build_parser()
    args = parser.parse_args(argv)

    logger = setup_logging(verbose=args.verbose)

    # --- Validation -------------------------------------------------
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type) if order_type == "STOP-LIMIT" else None
    except ValidationError as exc:
        logger.error("VALIDATION ERROR | %s", exc)
        print(f"FAILURE: invalid input - {exc}")
        return 1

    print_summary(symbol, side, order_type, quantity, price, stop_price)

    # --- Execution ----------------------------------------------------
    try:
        bot = BasicBot(testnet=True)
        summary = place_order(bot, symbol, side, order_type, quantity, price, stop_price)
    except BotAPIError as exc:
        print(f"FAILURE: {exc}")
        return 1
    except Exception as exc:  # unexpected errors: still fail gracefully
        logger.exception("UNEXPECTED ERROR")
        print(f"FAILURE: unexpected error - {exc}")
        return 1

    print_result(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""
trading_bot.bot
================
A small, structured package for placing orders on the Binance Futures
(USDT-M) Testnet.

Modules:
    logging_config  - centralized logging setup (console + file)
    validators      - CLI input validation
    client          - thin wrapper around the Binance Futures client
    orders          - order placement logic (Market / Limit / Stop-Limit)
    cli             - command-line entry point
"""

__version__ = "1.0.0"

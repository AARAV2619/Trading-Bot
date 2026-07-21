# About the log file in this folder

`sample_trading_bot.log` demonstrates the exact log format the bot produces
(one MARKET order, one LIMIT order, one bonus STOP-LIMIT order), generated
by exercising the full CLI -> validators -> client -> orders pipeline
end-to-end.

Because this was generated in an offline sandbox, the Binance responses in
it are from a stub client standing in for the real API (same response
shape as `python-binance`'s `futures_create_order`). When you run the bot
yourself against `https://testnet.binancefuture.com` with your own API
keys, a real `trading_bot.log` with genuine order IDs/prices will be
created here automatically — that real file is what should accompany the
final submission.

"""
Input validation for CLI arguments.

Keeping validation in one place means both the CLI layer and any future
UI layer (e.g. a lightweight web front-end) can reuse the same rules and
get the same clear error messages.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP-LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


class ValidationError(Exception):
    """Raised when user-supplied CLI input fails validation."""


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Expected a trading pair like 'BTCUSDT' "
            "(uppercase letters/digits, 5-20 characters)."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity must be a number, got '{quantity}'.")
    if quantity <= 0:
        raise ValidationError(f"Quantity must be greater than 0, got {quantity}.")
    return quantity


def validate_price(price, order_type: str, field_name: str = "price"):
    """
    price is required for LIMIT and STOP-LIMIT orders, and must be > 0.
    For MARKET orders, price is not required and is returned as None.
    """
    if order_type == "MARKET":
        return None
    if price is None:
        raise ValidationError(f"'{field_name}' is required for {order_type} orders.")
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValidationError(f"'{field_name}' must be a number, got '{price}'.")
    if price <= 0:
        raise ValidationError(f"'{field_name}' must be greater than 0, got {price}.")
    return price


def validate_stop_price(stop_price, order_type: str):
    return validate_price(stop_price, order_type, field_name="stop_price")

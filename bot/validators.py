class ValidationError(ValueError):
    """Raised when CLI input fails validation."""


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}


def validate_symbol(symbol: str) -> str:
    if not symbol or not symbol.isalnum():
        raise ValidationError(f"Invalid symbol: {symbol!r}. Expected e.g. BTCUSDT")
    return symbol.upper()


def validate_side(side: str) -> str:
    side = side.upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Side must be one of {sorted(VALID_SIDES)}, got {side!r}")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"Order type must be one of {sorted(VALID_ORDER_TYPES)}, got {order_type!r}")
    return order_type


def validate_quantity(quantity: float) -> float:
    if quantity is None or quantity <= 0:
        raise ValidationError(f"Quantity must be a positive number, got {quantity}")
    return quantity


def validate_price(order_type: str, price):
    if order_type in {"LIMIT", "STOP"} and (price is None or price <= 0):
        raise ValidationError(f"{order_type} orders require a positive --price")
    return price


def validate_stop_price(order_type: str, stop_price):
    if order_type == "STOP" and (stop_price is None or stop_price <= 0):
        raise ValidationError("STOP orders require a positive --stop-price")
    return stop_price

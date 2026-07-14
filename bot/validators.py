from typing import Any, Dict, Optional
from bot.exceptions import ValidationError

def validate_order_params(
    symbol: Optional[str],
    side: Optional[str],
    order_type: Optional[str],
    quantity: Optional[float],
    price: Optional[float] = None
) -> Dict[str, Any]:
    """
    Validates Binance Futures order parameters.
    
    Checks:
      - symbol is not empty
      - side is BUY or SELL (case-insensitive, normalized to uppercase)
      - order_type is MARKET or LIMIT (case-insensitive, normalized to uppercase)
      - quantity > 0
      - LIMIT requires price
      - price > 0 (if provided)
      
    Returns a dictionary of normalized, validated parameters:
      {
        "symbol": str,
        "side": str,
        "order_type": str,
        "quantity": float,
        "price": Optional[float]
      }
      
    Raises:
      ValidationError: If any of the validations fail.
    """
    # 1. Symbol Validation
    if not symbol or not isinstance(symbol, str) or not symbol.strip():
        raise ValidationError("Validation Error: Symbol cannot be empty.")
    
    normalized_symbol = symbol.strip().upper()

    # 2. Side Validation
    if not side or not isinstance(side, str):
        raise ValidationError("Validation Error: Side must be a string ('BUY' or 'SELL').")
    
    normalized_side = side.strip().upper()
    if normalized_side not in ("BUY", "SELL"):
        raise ValidationError(f"Validation Error: Invalid side '{side}'. Side must be 'BUY' or 'SELL'.")

    # 3. Order Type Validation
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Validation Error: Order type must be a string ('MARKET' or 'LIMIT').")
    
    normalized_type = order_type.strip().upper()
    if normalized_type not in ("MARKET", "LIMIT"):
        raise ValidationError(f"Validation Error: Invalid order type '{order_type}'. Type must be 'MARKET' or 'LIMIT'.")

    # 4. Quantity Validation
    if quantity is None:
        raise ValidationError("Validation Error: Quantity is required.")
    
    try:
        qty_val = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Validation Error: Quantity '{quantity}' must be a numeric value.")
    
    if qty_val <= 0:
        raise ValidationError(f"Validation Error: Quantity must be greater than 0. Got {qty_val}.")

    # 5. Price / Limit Validation
    price_val = None
    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("Validation Error: Price is required for LIMIT orders.")
        
        try:
            price_val = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Validation Error: Price '{price}' must be a numeric value.")
            
        if price_val <= 0:
            raise ValidationError(f"Validation Error: Price must be greater than 0. Got {price_val}.")
    elif price is not None:
        # If price is provided for a MARKET order, we check it or warn, but standard futures market orders don't use it.
        # Let's validate it is numeric if provided anyway, or simply ignore it. Let's raise an error or ignore it.
        # Enforcing standard parameters:
        try:
            price_val = float(price)
            if price_val <= 0:
                raise ValidationError(f"Validation Error: Price must be greater than 0. Got {price_val}.")
        except (ValueError, TypeError):
            raise ValidationError(f"Validation Error: Price '{price}' must be a numeric value.")

    return {
        "symbol": normalized_symbol,
        "side": normalized_side,
        "order_type": normalized_type,
        "quantity": qty_val,
        "price": price_val,
    }

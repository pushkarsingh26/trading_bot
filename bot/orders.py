from typing import Optional
from bot.client import BinanceFuturesClient
from bot.exceptions import TradingBotError
from bot.logging_config import logger

def print_order_summary(
    symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None
) -> None:
    """Prints the order details prior to placement."""
    print("\n=========================")
    print("ORDER SUMMARY")
    print("=========================")
    print(f"Symbol:     {symbol}")
    print(f"Side:       {side}")
    print(f"Order Type: {order_type}")
    print(f"Quantity:   {quantity}")
    if order_type == "LIMIT" or price is not None:
        print(f"Price:      {price}")
    print("=========================\n")


def print_order_response(response: dict) -> None:
    """Prints the formatted response received from the Binance API."""
    order_id = response.get("orderId")
    status = response.get("status")
    executed_qty = response.get("executedQty")
    orig_qty = response.get("origQty")
    side = response.get("side")
    order_type = response.get("type")
    
    # Process average price: if 0 or not provided, mark as N/A
    avg_price = response.get("avgPrice")
    avg_price_str = "N/A"
    if avg_price is not None:
        try:
            avg_price_float = float(avg_price)
            if avg_price_float > 0:
                avg_price_str = f"{avg_price_float:.8g}"
        except (ValueError, TypeError):
            if str(avg_price).strip() and str(avg_price) != "0":
                avg_price_str = str(avg_price)

    print("\n=========================")
    print("ORDER RESPONSE")
    print("=========================")
    print(f"Order ID:          {order_id}")
    print(f"Status:            {status}")
    print(f"Executed Quantity: {executed_qty}")
    print(f"Average Price:     {avg_price_str}")
    print(f"Original Quantity: {orig_qty}")
    print(f"Side:              {side}")
    print(f"Type:              {order_type}")
    print("=========================\n")


def place_order(
    symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None
) -> dict:
    """
    Executes the order placement workflow:
      1. Prints order summary.
      2. Contacts the Binance client wrapper to execute the order.
      3. Prints the order response.
      4. Prints status messages.
      
    Raises:
      TradingBotError: If order execution fails.
    """
    print_order_summary(symbol, side, order_type, quantity, price)
    
    try:
        # Retrieve client instance and execute order
        client = BinanceFuturesClient()
        response = client.execute_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price
        )
        
        print_order_response(response)
        print("Order placed successfully.")
        return response
        
    except Exception as e:
        print("\nOrder failed.")
        # Re-raise to let the entry point handle output and graceful error messaging
        raise e

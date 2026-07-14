import sys
from typing import Optional

from bot.exceptions import (
    TradingBotError,
    ValidationError,
    AuthenticationError,
    NetworkError,
    BinanceAPIError,
)
from bot.validators import validate_order_params
from bot.orders import place_order
from bot.logging_config import logger
from cli import parse_arguments, is_cli_mode

def run_interactive_mode() -> None:
    """Runs a clean interactive menu for placing orders."""
    while True:
        try:
            print("\n======================")
            print("Binance Futures Bot")
            print("======================")
            print("1. Market Order")
            print("2. Limit Order")
            print("3. Exit")
            
            choice = input("\nSelect an option (1-3): ").strip()
            
            if choice == "3":
                print("Exiting. Goodbye!")
                break
                
            elif choice in ("1", "2"):
                order_type = "MARKET" if choice == "1" else "LIMIT"
                
                symbol = input("Enter Symbol (e.g., BTCUSDT): ").strip()
                side = input("Enter Side (BUY or SELL): ").strip()
                qty_str = input("Enter Quantity: ").strip()
                
                qty: Optional[float] = None
                if qty_str:
                    try:
                        qty = float(qty_str)
                    except ValueError:
                        print("\nValidation Error: Quantity must be a numeric value.")
                        logger.error(f"Interactive input quantity '{qty_str}' is non-numeric.")
                        continue
                
                price: Optional[float] = None
                if order_type == "LIMIT":
                    price_str = input("Enter Price: ").strip()
                    if price_str:
                        try:
                            price = float(price_str)
                        except ValueError:
                            print("\nValidation Error: Price must be a numeric value.")
                            logger.error(f"Interactive input price '{price_str}' is non-numeric.")
                            continue
                            
                # Perform parameter validation
                validated = validate_order_params(
                    symbol=symbol,
                    side=side,
                    order_type=order_type,
                    quantity=qty,
                    price=price
                )
                
                # Execute order
                place_order(
                    symbol=validated["symbol"],
                    side=validated["side"],
                    order_type=validated["order_type"],
                    quantity=validated["quantity"],
                    price=validated["price"]
                )
                
            else:
                print("Invalid choice. Please enter 1, 2, or 3.")
                
        except ValidationError as e:
            print(f"\n{e}")
            logger.error(f"Validation failed in interactive mode: {e}")
        except AuthenticationError as e:
            print(f"\nAuthentication Error: {e}")
            logger.error(f"Authentication failed in interactive mode: {e}")
        except NetworkError as e:
            print(f"\nNetwork Error: {e}")
            logger.error(f"Network error in interactive mode: {e}")
        except BinanceAPIError as e:
            print(f"\nBinance API Error: {e}")
            logger.error(f"Binance API error in interactive mode: {e}")
        except TradingBotError as e:
            print(f"\nTrading Bot Error: {e}")
            logger.error(f"Trading bot error in interactive mode: {e}")
        except KeyboardInterrupt:
            print("\n\nOperation cancelled. Returning to menu.")
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")
            logger.error(f"Unexpected error in interactive mode: {e}", exc_info=True)


def run_cli_mode() -> None:
    """Runs the bot using parameters passed via command line arguments."""
    args = parse_arguments()
    
    try:
        # Run parameter validation
        validated = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price
        )
        
        # Execute order
        place_order(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"]
        )
        
    except ValidationError as e:
        print(f"\n{e}", file=sys.stderr)
        logger.error(f"Validation failed: {e}")
        sys.exit(1)
    except AuthenticationError as e:
        print(f"\nAuthentication Error: {e}", file=sys.stderr)
        logger.error(f"Authentication failed: {e}")
        sys.exit(1)
    except NetworkError as e:
        print(f"\nNetwork Error: {e}", file=sys.stderr)
        logger.error(f"Network error: {e}")
        sys.exit(1)
    except BinanceAPIError as e:
        print(f"\nBinance API Error: {e}", file=sys.stderr)
        logger.error(f"Binance API error: {e}")
        sys.exit(1)
    except TradingBotError as e:
        print(f"\nTrading Bot Error: {e}", file=sys.stderr)
        logger.error(f"Trading bot error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}", file=sys.stderr)
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)


def main() -> None:
    """Ties together interactive mode and CLI mode."""
    try:
        if is_cli_mode():
            run_cli_mode()
        else:
            run_interactive_mode()
    except KeyboardInterrupt:
        print("\nProgram execution aborted by user. Exiting.")
        sys.exit(0)


if __name__ == "__main__":
    main()

import argparse
import sys

def parse_arguments() -> argparse.Namespace:
    """
    Parses command line arguments for the trading bot.
    If no arguments are provided, returns a Namespace with all None values,
    which will flag the main entrypoint to trigger interactive mode.
    """
    parser = argparse.ArgumentParser(
        description="Binance USDT-M Futures Testnet Trading Bot",
        epilog="Examples:\n"
               "  python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001\n"
               "  python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--symbol",
        type=str,
        help="The futures trading pair symbol (e.g., BTCUSDT)"
    )
    
    parser.add_argument(
        "--side",
        type=str,
        help="Order side: BUY or SELL"
    )
    
    parser.add_argument(
        "--type",
        dest="order_type",  # Rename to order_type to avoid shadows
        type=str,
        help="Order type: MARKET or LIMIT"
    )
    
    parser.add_argument(
        "--quantity",
        type=float,
        help="Quantity to trade (e.g., 0.001)"
    )
    
    parser.add_argument(
        "--price",
        type=float,
        help="Order price (required for LIMIT orders)"
    )
    
    return parser.parse_args()

def is_cli_mode() -> bool:
    """
    Determines if CLI mode should be executed.
    Returns True if any arguments were provided to sys.argv,
    excluding the script name itself and help flags.
    """
    # If standard --help or -h was used, argparse handles it and exits.
    # If any arguments are provided, we run CLI mode.
    return len(sys.argv) > 1

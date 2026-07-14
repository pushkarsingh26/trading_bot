import os
import requests
from typing import Optional
from dotenv import load_dotenv
from binance.client import Client  # type: ignore
from binance.exceptions import BinanceAPIException  # type: ignore

from bot.exceptions import AuthenticationError, NetworkError, BinanceAPIError, TradingBotError
from bot.logging_config import logger

# Load environment variables from .env
load_dotenv()

class BinanceFuturesClient:
    """
    A reusable client wrapper for Binance USDT-M Futures Testnet.
    Uses the Singleton pattern to ensure only one Client instance is created.
    """
    _instance = None
    _client = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(BinanceFuturesClient, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        # Prevent re-initialization of client
        if self._client is None:
            self._init_client()

    def _init_client(self) -> None:
        """Loads credentials and initializes the python-binance client."""
        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            error_msg = (
                "BINANCE_API_KEY and BINANCE_API_SECRET "
                "must be set in your .env file."
            )
            logger.error(f"Authentication Error: {error_msg}")
            raise AuthenticationError(error_msg)

        logger.info("Initializing Binance Futures Testnet client wrapper...")
        
        try:
            # Connect to Binance Futures Testnet (testnet=True)
            self._client = Client(api_key, api_secret, testnet=True)
            
            # Verify connectivity immediately
            logger.info("Verifying connectivity to Binance Futures Testnet...")
            self._client.futures_ping()
            logger.info("Connectivity verified successfully.")
            
        except BinanceAPIException as e:
            err_msg = f"Failed to authenticate or connect to Binance API: {e.message}"
            logger.error(f"{err_msg} (Binance Code: {e.code})", exc_info=True)
            raise AuthenticationError(err_msg) from e
            
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            err_msg = f"Network connection failure during initialization: {str(e)}"
            logger.error(err_msg, exc_info=True)
            raise NetworkError(err_msg) from e
            
        except Exception as e:
            err_msg = f"Unexpected error initializing client: {str(e)}"
            logger.error(err_msg, exc_info=True)
            raise TradingBotError(err_msg) from e

    def execute_order(
        self, symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None
    ) -> dict:
        """
        Sends an order creation request to Binance Futures Testnet.
        
        Handles and wraps exceptions into clean custom exceptions.
        Logs endpoints, parameters, and API responses.
        """
        endpoint = "POST /fapi/v1/order"
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good Till Cancelled is standard for Limit orders

        logger.info(f"API Request: {endpoint} | Parameters: {params}")

        try:
            # Make the API call to place a futures order
            response = self._client.futures_create_order(**params)
            
            logger.info(f"API Response: {response}")
            return response
            
        except BinanceAPIException as e:
            # E.g. Code -1121 = Invalid Symbol, Code -2015 = Invalid API-key, etc.
            err_msg = f"Binance API error: {e.message}"
            logger.error(f"{err_msg} | Code: {e.code} | Parameters: {params}", exc_info=True)
            raise BinanceAPIError(message=e.message, code=e.code) from e
            
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            err_msg = f"Network failure when placing order for symbol {symbol}: {str(e)}"
            logger.error(err_msg, exc_info=True)
            raise NetworkError(err_msg) from e
            
        except Exception as e:
            err_msg = f"Unexpected exception occurred while placing order: {str(e)}"
            logger.error(err_msg, exc_info=True)
            raise TradingBotError(err_msg) from e

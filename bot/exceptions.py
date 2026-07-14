class TradingBotError(Exception):
    """Base exception class for all Trading Bot errors."""
    pass


class ValidationError(TradingBotError):
    """Exception raised when CLI arguments or interactive inputs fail validation."""
    pass


class AuthenticationError(TradingBotError):
    """Exception raised when API keys are missing, invalid, or failed verification."""
    pass


class NetworkError(TradingBotError):
    """Exception raised for connection issues, timeouts, or DNS resolution failures."""
    pass


class BinanceAPIError(TradingBotError):
    """Exception raised for errors returned directly by the Binance API."""
    def __init__(self, message: str, code: int = None):
        super().__init__(message)
        self.code = code
        self.message = message

    def __str__(self) -> str:
        if self.code:
            return f"BinanceAPIError(code={self.code}): {self.message}"
        return f"BinanceAPIError: {self.message}"

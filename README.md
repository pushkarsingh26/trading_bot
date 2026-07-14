# Binance USDT-M Futures Testnet Trading Bot

A production-ready, modular, and robust Python command-line utility for interacting with the **Binance USDT-M Futures Testnet**. Built using Python 3.12+ and the standard `python-binance` library, this bot separates CLI parsing, input validation, client management, logging, and exception handling into clean, reusable layers.

---

## Features

- **Multi-Order Support**: Connects to the Binance Futures Testnet to place both `MARKET` and `LIMIT` orders on both the `BUY` and `SELL` sides.
- **Robust Local Validation**: Validates all inputs (non-empty symbols, positive quantities, positive prices, required prices for limit orders) locally before making network calls.
- **Interactive Mode**: If run without CLI arguments, the bot starts an interactive console menu prompting the user step-by-step.
- **Structured Client Wrapper**: Automatically connects to the Futures Testnet environment, manages connection lifecycle (reusing one connection), and maps API/network exceptions to custom domain exceptions.
- **Thread-safe Rotating Logs**: Logs critical information (timestamps, API requests, endpoints, parameters, responses, and stack trace tracebacks) into `logs/trading_bot.log` with a max limit of 5MB per file and a rotating retention policy.
- **Clean Exception Handling**: Logs full track traces in the background while displaying elegant, user-friendly error messages on standard output/error.

---

## Project Structure

```text
trading_bot/
│
├── bot/
│   ├── __init__.py           # Package-level imports and exports
│   ├── client.py             # Reusable Binance Futures Testnet client wrapper
│   ├── orders.py             # Printing logic and order orchestration
│   ├── validators.py         # Local domain input parameter validation
│   ├── logging_config.py     # Automatically configures logs directory & rotating handler
│   └── exceptions.py         # Custom trading bot exceptions (domain errors)
│
├── logs/                     # Created automatically; holds the rotating log files
│   └── trading_bot.log
│
├── cli.py                    # Parser configuration using argparse
├── .env.example              # Sample environment template
├── .gitignore                # Tells Git to ignore .env, pycache files, and logs/
├── README.md                 # Complete project documentation
├── requirements.txt          # List of project dependencies
└── main.py                   # Entrypoint coordinating CLI and Interactive modes
```

---

## Requirements

- Python 3.12 or newer
- Binance Futures Testnet Account & API Keys
- Active Internet Connection

---

## Installation

### 1. Clone or Move to Workspace
Ensure the project is located within your workspace. Open a command prompt or terminal in the `trading_bot/` directory.

### 2. Create and Activate a Virtual Environment
Run the following commands to isolate dependencies:

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install the required packages using pip:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to a new file named `.env`:
```bash
cp .env.example .env
```
Open `.env` and fill in your Binance Futures Testnet API Key and Secret:
```env
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

---

## How to Obtain Binance Futures Testnet API Keys

1. Visit the [Binance Futures Testnet Portal](https://testnet.binancefuture.com).
2. Log in using your email, phone, Google, or Apple account (if you don't have a testnet account, you can create one instantly).
3. Scroll down to the bottom panel of the trading terminal where you will find tabs like **Positions**, **Open Orders**, **Order History**, etc.
4. Select the **API Key** tab.
5. Click on **Register API Key**.
6. Generate the API Key and Secret. Copy them immediately into your `.env` file (the secret key will only be shown once!).

---

## Running Examples

The bot supports both CLI mode and Interactive mode.

### CLI Mode

#### Placing a MARKET BUY Order
To buy `0.001` BTC on the market:
```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### Placing a LIMIT SELL Order
To set a sell order for `0.001` BTC at `$95,000`:
```bash
python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000
```

---

### Interactive Mode

Simply run the script with no arguments:
```bash
python main.py
```
This launches a clean terminal menu:
```text
======================
Binance Futures Bot
======================
1. Market Order
2. Limit Order
3. Exit

Select an option (1-3): 1
Enter Symbol (e.g., BTCUSDT): ETHUSDT
Enter Side (BUY or SELL): BUY
Enter Quantity: 0.01
```

---

## Expected Output

### Success (CLI Market Buy Order)
```text
=========================
ORDER SUMMARY
=========================
Symbol:     BTCUSDT
Side:       BUY
Order Type: MARKET
Quantity:   0.001
=========================


=========================
ORDER RESPONSE
=========================
Order ID:          123456789
Status:            FILLED
Executed Quantity: 0.001
Average Price:     94625.5
Original Quantity: 0.001
Side:              BUY
Type:              MARKET
=========================

Order placed successfully.
```

### Validation Failure (Missing Limit Price)
```text
Validation Error: Price is required for LIMIT orders.
```

### Connection/Authentication Error (Invalid API Key)
```text
Authentication Error: Failed to authenticate or connect to Binance API: Invalid API-key, IP, or Typer.
```

---

## Logging Information

All logs are written to [logs/trading_bot.log](file:///c:/Users/aishw/Desktop/Projects/Binance%20Futures%20Testnet/trading_bot/logs/trading_bot.log).
Logs capture detailed contextual info for troubleshooting without displaying sensitive credential trace logs to the end user:
- **Timestamp**
- **Log Level** (DEBUG, INFO, ERROR)
- **API Requests**: Endpoints targeted and non-sensitive payload arguments.
- **API Responses**: Key structure and payloads.
- **Tracebacks**: Detailed Python exception stacks are recorded for unexpected runtime errors.

File size is managed automatically. When `trading_bot.log` reaches 5 MB, it is rolled over to `trading_bot.log.1`, up to a maximum of 5 history backups.

---

## Error Handling

The application handles common and uncommon failure modes cleanly:
- **`ValidationError`**: Raised when local checks fail. Prints a direct, friendly error message to standard output or standard error and exits (CLI) or returns to the menu (Interactive).
- **`AuthenticationError`**: Raised if API key/secret is missing from `.env` or if Binance returns authentication failures.
- **`NetworkError`**: Raised on timeouts, network drops, or DNS resolution failures.
- **`BinanceAPIError`**: Raised for API constraints (e.g., placing orders for non-existent symbols, insufficient margin balance, ordering below minimum step sizes, etc.).
- **`KeyboardInterrupt`**: Interrupted executions abort cleanly without printing ugly tracebacks to the console.

---

## Assumptions & Design Decisions

1. **Binance Futures API Details**: We route requests to the USDT-Margined Futures Testnet. `python-binance` does this internally when `testnet=True` is provided to `Client`.
2. **Order Constraints**: Binance API enforces trading pair constraints (minimum quantity, price steps, and tick sizes). For instance, BTCUSDT quantity cannot be less than `0.001`. This application relies on the Binance API to validate exchange limits; local validation ensures type-safety and sensible value domains.
3. **No Strategy Logic**: In accordance with the instructions, the bot is purely execution-oriented and contains no automatic strategy loops.
4. **Time in Force**: For LIMIT orders, `timeInForce` is set to `GTC` (Good Till Cancel) by default.

---

## Future Improvements

1. **Exchange Rules Fetching**: Fetch `/fapi/v1/exchangeInfo` dynamically on startup to validate quantity step sizes and price tick sizes locally, avoiding unnecessary API calls.
2. **Hedge Mode Support**: Add a command-line flag or interactive prompt for `positionSide` (`LONG` / `SHORT`) to support dual position mode.
3. **Close-Position Support**: Add specialized order types like `STOP_MARKET` or `TAKE_PROFIT_MARKET` with a `closePosition=True` parameter.

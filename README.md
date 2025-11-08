# Financial Research Data Pipeline

This project provides a Python script to fetch daily stock price data for multiple tickers using the yfinance library and store the raw data as CSV files.

## Features

- Fetch daily stock data for multiple tickers simultaneously
- Automatic creation of `raw_data` folder
- CSV file output with naming convention: `ticker_date.csv`
- Comprehensive logging and error handling
- Configurable date ranges
- Easy to extend for additional tickers
- **Data cleaning and normalization** with automatic null value removal
- **Standardized column names** (date, open, high, low, close, volume)
- **Cleaned data storage** in separate `cleaned_data` folder

## Installation

1. Clone or download this repository
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the script with default settings (fetches 1 year of data for AAPL, MSFT, TSLA, GOOGL, AMZN):

```bash
python stock_data_fetcher.py
```

### Data Cleaning

After fetching raw data, clean and normalize it:

```bash
python data_cleaner.py
```

### Customizing Tickers

Edit the `tickers` list in the `main()` function of `stock_data_fetcher.py`:

```python
tickers = ["AAPL", "MSFT", "TSLA", "GOOGL", "AMZN", "NVDA", "META"]
```

### Customizing Date Ranges

Uncomment and modify the date variables in the `main()` function:

```python
# start_date = "2023-01-01"
# end_date = "2024-01-01"
```

Then pass them to the fetcher:

```python
results = fetcher.fetch_multiple_tickers(tickers, start_date, end_date)
```

### Programmatic Usage

You can also use the `StockDataFetcher` class in your own scripts:

```python
from stock_data_fetcher import StockDataFetcher

# Initialize fetcher
fetcher = StockDataFetcher()

# Fetch data for specific tickers
tickers = ["AAPL", "MSFT"]
results = fetcher.fetch_multiple_tickers(tickers, "2023-01-01", "2024-01-01")

# Or fetch individual ticker
data = fetcher.fetch_stock_data("AAPL", "2023-01-01", "2024-01-01")
if data is not None:
    fetcher.save_to_csv(data, "AAPL")
```

### Data Cleaning Usage

Use the `DataCleaner` class to clean and normalize your data:

```python
from data_cleaner import DataCleaner

# Initialize cleaner
cleaner = DataCleaner()

# Clean all files in raw_data folder
results = cleaner.process_all_files()

# Or clean a specific file
cleaned_path = cleaner.process_single_file("raw_data/AAPL_20241201.csv")

# Get cleaning summary
summary = cleaner.get_cleaning_summary(results)
print(f"Successfully cleaned {summary['successful']} out of {summary['total_files']} files")
```

### Database Loading Usage

Use the `DatabaseLoader` class to load data into PostgreSQL:

```python
from database_loader import DatabaseLoader

# Initialize loader with default connection
loader = DatabaseLoader()

# Test connection and create tables
if loader.test_connection():
    loader.create_tables()
    
    # Load all cleaned files
    results = loader.load_all_files()
    
    # Get loading summary
    summary = loader.get_loading_summary(results)
    print(f"Loaded {summary['total_records']} records from {summary['successful']} files")

# Close connection
loader.close_connection()
```

### API Usage

The FastAPI service provides REST endpoints for accessing stock data:

```python
# Start the API server
python start_api.py

# Or run directly
python stock_api.py
```

**Available Endpoints:**
- `GET /stocks/{ticker}` - Latest stock information
- `GET /analysis/{ticker}` - Technical analysis and metrics
- `GET /stocks` - List all available tickers
- `GET /health` - API health check
- `GET /docs` - Interactive API documentation

**Example API Calls:**
```bash
# Get latest stock info for AAPL
curl http://localhost:8000/stocks/AAPL

# Get technical analysis for MSFT
curl http://localhost:8000/analysis/MSFT

# List all available tickers
curl http://localhost:8000/stocks
```

## Output

### Raw Data

The script creates a `raw_data` folder containing CSV files with the following naming convention:
- `AAPL_20241201.csv` (for data fetched on December 1, 2024)
- `MSFT_20241201.csv`
- `TSLA_20241201.csv`
- etc.

Each raw CSV file contains the following columns:
- **Date**: Trading date
- **Open**: Opening price
- **High**: Highest price during the day
- **Low**: Lowest price during the day
- **Close**: Closing price
- **Volume**: Trading volume
- **Dividends**: Dividend payments
- **Stock Splits**: Stock split events

### Cleaned Data

The data cleaner creates a `cleaned_data` folder with normalized CSV files:
- `AAPL_cleaned_20241201.csv`
- `MSFT_cleaned_20241201.csv`
- `TSLA_cleaned_20241201.csv`
- etc.

Cleaned data features:
- **Normalized column names**: date, open, high, low, close, volume, dividends, stock_splits
- **No null values**: Rows with missing essential data are removed
- **Proper data types**: Dates as datetime, prices as numeric
- **Sorted by date**: Chronological order for analysis

## Configuration

### Default Settings

- **Raw data folder**: `raw_data/`
- **Cleaned data folder**: `cleaned_data/`
- **Default date range**: 1 year from today
- **Logging level**: INFO
- **Default tickers**: AAPL, MSFT, TSLA, GOOGL, AMZN

### Database Configuration

The database loader uses environment variables for configuration:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=financial_research
export DB_USER=postgres
export DB_PASSWORD=your_password
```

Or set them in your Python environment:

```python
import os
os.environ['DB_HOST'] = 'localhost'
os.environ['DB_PORT'] = '5432'
os.environ['DB_NAME'] = 'financial_research'
os.environ['DB_USER'] = 'postgres'
os.environ['DB_PASSWORD'] = 'your_password'
```

### Logging

The script provides detailed logging including:
- Data fetch progress
- Success/failure status for each ticker
- File save confirmations
- Error messages with details

## Error Handling

The script handles various error scenarios:
- Network connectivity issues
- Invalid ticker symbols
- API rate limiting
- File system errors
- Data availability issues

## Dependencies

- **yfinance**: Yahoo Finance API wrapper
- **pandas**: Data manipulation and CSV export
- **numpy**: Numerical operations
- **requests**: HTTP requests (required by yfinance)
- **sqlalchemy**: Database ORM and connection management
- **psycopg2-binary**: PostgreSQL adapter for Python
- **fastapi**: Modern web framework for building APIs
- **uvicorn**: ASGI server for running FastAPI applications

## Data Pipeline

The complete workflow consists of four main steps:

1. **Data Fetching** (`stock_data_fetcher.py`)
   - Fetch stock data from Yahoo Finance
   - Save raw data to `raw_data/` folder
   - Handle multiple tickers and date ranges

2. **Data Cleaning** (`data_cleaner.py`)
   - Read raw CSV files
   - Remove null values and normalize data
   - Standardize column names
   - Save cleaned data to `cleaned_data/` folder

3. **Database Loading** (`database_loader.py`)
   - Connect to PostgreSQL using SQLAlchemy
   - Create `stock_prices` table with proper schema
   - Load cleaned data into database
   - Handle data validation and error reporting

4. **API Service** (`stock_api.py`)
   - FastAPI web service for data access
   - REST endpoints for stock data and analysis
   - Real-time calculations and metrics
   - Interactive API documentation

## Troubleshooting

### Common Issues

1. **"No data found" warnings**: Some tickers may not have data for the specified date range
2. **Network errors**: Check your internet connection and firewall settings
3. **Rate limiting**: Yahoo Finance may limit requests; add delays if processing many tickers

### Database Issues

1. **Connection errors**: Ensure PostgreSQL is running and accessible
2. **Authentication errors**: Verify username/password in environment variables
3. **Table creation errors**: Check if you have CREATE privileges on the database
4. **Data insertion errors**: Ensure cleaned data has all required columns

### Database Setup

If you need to set up PostgreSQL manually:

1. **Install PostgreSQL** on your system
2. **Create database**: `CREATE DATABASE financial_research;`
3. **Run setup script**: `psql -d financial_research -f setup_database.sql`
4. **Set environment variables** for connection details

### Adding Delays

If you encounter rate limiting, you can add delays between requests:

```python
import time

for ticker in tickers:
    # ... fetch data ...
    time.sleep(1)  # 1 second delay between requests
```

## License

This project is open source and available under the MIT License.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve this project. 
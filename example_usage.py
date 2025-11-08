#!/usr/bin/env python3
"""
Example usage of the StockDataFetcher class

This script demonstrates various ways to use the StockDataFetcher
for fetching and saving stock data.
"""

from stock_data_fetcher import StockDataFetcher
import logging

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO)

def example_basic_usage():
    """Example 1: Basic usage with default settings"""
    print("\n=== Example 1: Basic Usage ===")
    
    fetcher = StockDataFetcher()
    tickers = ["AAPL", "MSFT"]
    
    # Fetch data for the last year
    results = fetcher.fetch_multiple_tickers(tickers)
    
    print("Results:", results)

def example_custom_dates():
    """Example 2: Custom date range"""
    print("\n=== Example 2: Custom Date Range ===")
    
    fetcher = StockDataFetcher()
    tickers = ["TSLA", "GOOGL"]
    
    # Fetch data for a specific period
    start_date = "2023-06-01"
    end_date = "2023-12-01"
    
    results = fetcher.fetch_multiple_tickers(tickers, start_date, end_date)
    
    print("Results:", results)

def example_individual_ticker():
    """Example 3: Fetch individual ticker data"""
    print("\n=== Example 3: Individual Ticker ===")
    
    fetcher = StockDataFetcher()
    
    # Fetch data for a single ticker
    data = fetcher.fetch_stock_data("AMZN", "2023-01-01", "2023-06-01")
    
    if data is not None:
        print(f"Fetched {len(data)} records for AMZN")
        print("First few rows:")
        print(data.head())
        
        # Save to CSV
        csv_path = fetcher.save_to_csv(data, "AMZN", "20230601")
        print(f"Saved to: {csv_path}")
    else:
        print("Failed to fetch AMZN data")

def example_custom_folder():
    """Example 4: Custom data folder"""
    print("\n=== Example 4: Custom Data Folder ===")
    
    # Use a custom folder name
    fetcher = StockDataFetcher("custom_data")
    
    tickers = ["NVDA", "META"]
    results = fetcher.fetch_multiple_tickers(tickers)
    
    print("Results:", results)

if __name__ == "__main__":
    print("Stock Data Fetcher Examples")
    print("=" * 40)
    
    try:
        example_basic_usage()
        example_custom_dates()
        example_individual_ticker()
        example_custom_folder()
        
        print("\n" + "=" * 40)
        print("All examples completed successfully!")
        
    except Exception as e:
        print(f"Error running examples: {e}")
        print("Make sure you have installed the required dependencies:")
        print("pip install -r requirements.txt") 
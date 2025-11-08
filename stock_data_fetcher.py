#!/usr/bin/env python3
"""
Stock Data Fetcher

This script fetches daily stock price data for multiple tickers using the yfinance library
and stores the raw data as CSV files in a "raw_data" folder.

Usage:
    python stock_data_fetcher.py
"""

import yfinance as yf
import pandas as pd
import os
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class StockDataFetcher:
    def __init__(self, raw_data_folder="raw_data"):
        """
        Initialize the StockDataFetcher.
        
        Args:
            raw_data_folder (str): Folder to store raw CSV data
        """
        self.raw_data_folder = raw_data_folder
        self.create_data_folder()
    
    def create_data_folder(self):
        """Create the raw_data folder if it doesn't exist."""
        if not os.path.exists(self.raw_data_folder):
            os.makedirs(self.raw_data_folder)
            logger.info(f"Created folder: {self.raw_data_folder}")
    
    def fetch_stock_data(self, ticker, start_date=None, end_date=None):
        """
        Fetch stock data for a given ticker.
        
        Args:
            ticker (str): Stock ticker symbol
            start_date (str): Start date in YYYY-MM-DD format (default: 1 year ago)
            end_date (str): End date in YYYY-MM-DD format (default: today)
        
        Returns:
            pandas.DataFrame: Stock data or None if error occurs
        """
        try:
            # Set default dates if not provided
            if end_date is None:
                end_date = datetime.now().strftime('%Y-%m-%d')
            if start_date is None:
                start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            
            logger.info(f"Fetching data for {ticker} from {start_date} to {end_date}")
            
            # Create ticker object and fetch data
            stock = yf.Ticker(ticker)
            data = stock.history(start=start_date, end=end_date)
            
            if data.empty:
                logger.warning(f"No data found for {ticker}")
                return None
            
            logger.info(f"Successfully fetched {len(data)} records for {ticker}")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data for {ticker}: {str(e)}")
            return None
    
    def save_to_csv(self, data, ticker, date_str=None):
        """
        Save stock data to CSV file.
        
        Args:
            data (pandas.DataFrame): Stock data to save
            ticker (str): Stock ticker symbol
            date_str (str): Date string for filename (default: today)
        
        Returns:
            str: Path to saved CSV file or None if error occurs
        """
        try:
            if date_str is None:
                date_str = datetime.now().strftime('%Y%m%d')
            
            filename = f"{ticker}_{date_str}.csv"
            filepath = os.path.join(self.raw_data_folder, filename)
            
            data.to_csv(filepath)
            logger.info(f"Saved {ticker} data to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving data for {ticker}: {str(e)}")
            return None
    
    def fetch_multiple_tickers(self, tickers, start_date=None, end_date=None):
        """
        Fetch data for multiple tickers and save as CSV files.
        
        Args:
            tickers (list): List of stock ticker symbols
            start_date (str): Start date in YYYY-MM-DD format
            end_date (str): End date in YYYY-MM-DD format
        
        Returns:
            dict: Dictionary mapping tickers to their CSV file paths
        """
        results = {}
        
        for ticker in tickers:
            logger.info(f"Processing ticker: {ticker}")
            
            # Fetch data
            data = self.fetch_stock_data(ticker, start_date, end_date)
            
            if data is not None:
                # Save to CSV
                csv_path = self.save_to_csv(data, ticker)
                if csv_path:
                    results[ticker] = csv_path
            else:
                results[ticker] = None
        
        return results

def main():
    """Main function to run the stock data fetcher."""
    
    # Define tickers to fetch
    tickers = ["AAPL", "MSFT", "TSLA", "GOOGL", "AMZN"]
    
    # Optional: Define custom date range
    # start_date = "2023-01-01"
    # end_date = "2024-01-01"
    
    # Initialize fetcher
    fetcher = StockDataFetcher()
    
    logger.info("Starting stock data fetch process...")
    logger.info(f"Tickers to process: {', '.join(tickers)}")
    
    # Fetch data for all tickers
    results = fetcher.fetch_multiple_tickers(tickers)
    
    # Print summary
    logger.info("\n" + "="*50)
    logger.info("FETCH SUMMARY")
    logger.info("="*50)
    
    successful = 0
    failed = 0
    
    for ticker, result in results.items():
        if result:
            logger.info(f"✓ {ticker}: {result}")
            successful += 1
        else:
            logger.error(f"✗ {ticker}: Failed to fetch data")
            failed += 1
    
    logger.info(f"\nTotal successful: {successful}")
    logger.info(f"Total failed: {failed}")
    logger.info("="*50)

if __name__ == "__main__":
    main() 
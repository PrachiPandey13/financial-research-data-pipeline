#!/usr/bin/env python3
"""
API Client for Stock Data API

This script demonstrates how to interact with the FastAPI endpoints
and can be used for testing the API functionality.
"""

import requests
import json
import time
from typing import Dict, Any, Optional

class StockAPIClient:
    """Client for interacting with the Stock Data API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def get_api_info(self) -> Dict[str, Any]:
        """Get API information from root endpoint."""
        try:
            response = self.session.get(f"{self.base_url}/")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting API info: {e}")
            return {}
    
    def get_stock_info(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Get latest stock information for a specific ticker.
        
        Args:
            ticker: Stock ticker symbol (e.g., AAPL, MSFT)
        
        Returns:
            Stock information dictionary or None if error
        """
        try:
            response = self.session.get(f"{self.base_url}/stocks/{ticker}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Retrieved stock info for {ticker.upper()}")
                return data
            elif response.status_code == 404:
                print(f"✗ Ticker '{ticker.upper()}' not found")
                return None
            else:
                print(f"✗ Error {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"✗ Request error for {ticker}: {e}")
            return None
    
    def get_stock_analysis(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Get comprehensive stock analysis for a specific ticker.
        
        Args:
            ticker: Stock ticker symbol (e.g., AAPL, MSFT)
        
        Returns:
            Stock analysis dictionary or None if error
        """
        try:
            response = self.session.get(f"{self.base_url}/analysis/{ticker}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Retrieved analysis for {ticker.upper()}")
                return data
            elif response.status_code == 404:
                print(f"✗ Ticker '{ticker.upper()}' not found")
                return None
            elif response.status_code == 400:
                print(f"✗ Insufficient data for {ticker.upper()}: {response.json().get('detail', 'Unknown error')}")
                return None
            else:
                print(f"✗ Error {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"✗ Request error for {ticker}: {e}")
            return None
    
    def get_available_tickers(self) -> Optional[list]:
        """
        Get list of all available tickers in the database.
        
        Returns:
            List of available ticker symbols or None if error
        """
        try:
            response = self.session.get(f"{self.base_url}/stocks")
            
            if response.status_code == 200:
                tickers = response.json()
                print(f"✓ Retrieved {len(tickers)} available tickers")
                return tickers
            else:
                print(f"✗ Error {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"✗ Request error: {e}")
            return None
    
    def health_check(self) -> bool:
        """
        Check API health status.
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            response = self.session.get(f"{self.base_url}/health")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ API Health: {data.get('status', 'unknown')}")
                print(f"  Database: {data.get('database', 'unknown')}")
                return True
            else:
                print(f"✗ API Health Check Failed: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"✗ Health check error: {e}")
            return False
    
    def print_stock_info(self, data: Dict[str, Any]):
        """Pretty print stock information."""
        if not data:
            return
        
        print(f"\n📊 Stock Information for {data['ticker']}")
        print("=" * 50)
        print(f"Date: {data['date']}")
        print(f"Open: ${data['open']:.2f}")
        print(f"High: ${data['high']:.2f}")
        print(f"Low: ${data['low']:.2f}")
        print(f"Close: ${data['close']:.2f}")
        print(f"Volume: {data['volume']:,}")
        print(f"Dividends: ${data['dividends']:.2f}")
        print(f"Stock Splits: {data['stock_splits']:.2f}")
    
    def print_stock_analysis(self, data: Dict[str, Any]):
        """Pretty print stock analysis."""
        if not data:
            return
        
        print(f"\n📈 Stock Analysis for {data['ticker']}")
        print("=" * 50)
        print(f"Latest Close: ${data['latest_close']:.2f}")
        print(f"20-Day Moving Average: ${data['moving_average_20']:.2f}")
        print(f"20-Day Volatility: {data['volatility_20']:.2%}")
        print(f"1-Day Change: {data['price_change_1d']:+.2f}%")
        print(f"5-Day Change: {data['price_change_5d']:+.2f}%")
        print(f"20-Day Change: {data['price_change_20d']:+.2f}%")
        print(f"20-Day Avg Volume: {data['volume_avg_20']:,}")
        print(f"20-Day High: ${data['high_20d']:.2f}")
        print(f"20-Day Low: ${data['low_20d']:.2f}")
        print(f"Last Updated: {data['last_updated']}")

def demo_api_usage():
    """Demonstrate API usage with example tickers."""
    print("🚀 Stock Data API Client Demo")
    print("=" * 50)
    
    # Initialize client
    client = StockAPIClient()
    
    # Check API health
    print("\n1. Checking API Health...")
    if not client.health_check():
        print("❌ API is not healthy. Please ensure the server is running.")
        return
    
    # Get API information
    print("\n2. Getting API Information...")
    api_info = client.get_api_info()
    if api_info:
        print(f"API: {api_info.get('message', 'Unknown')}")
        print(f"Version: {api_info.get('version', 'Unknown')}")
    
    # Get available tickers
    print("\n3. Getting Available Tickers...")
    tickers = client.get_available_tickers()
    if tickers:
        print(f"Available tickers: {', '.join(tickers[:10])}{'...' if len(tickers) > 10 else ''}")
        
        # Test with first few tickers
        test_tickers = tickers[:3]
    else:
        print("No tickers available. Using sample tickers for demo.")
        test_tickers = ["AAPL", "MSFT", "TSLA"]
    
    # Test stock info endpoint
    print("\n4. Testing Stock Info Endpoint...")
    for ticker in test_tickers:
        stock_info = client.get_stock_info(ticker)
        if stock_info:
            client.print_stock_info(stock_info)
        time.sleep(0.5)  # Small delay between requests
    
    # Test stock analysis endpoint
    print("\n5. Testing Stock Analysis Endpoint...")
    for ticker in test_tickers:
        analysis = client.get_stock_analysis(ticker)
        if analysis:
            client.print_stock_analysis(analysis)
        time.sleep(0.5)  # Small delay between requests
    
    print("\n✅ Demo completed successfully!")
    print("\nTo run your own queries:")
    print("  client = StockAPIClient()")
    print("  stock_info = client.get_stock_info('AAPL')")
    print("  analysis = client.get_stock_analysis('MSFT')")

def interactive_mode():
    """Interactive mode for testing specific tickers."""
    print("\n🔍 Interactive Mode")
    print("=" * 30)
    
    client = StockAPIClient()
    
    while True:
        print("\nOptions:")
        print("1. Get stock info")
        print("2. Get stock analysis")
        print("3. List available tickers")
        print("4. Health check")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            ticker = input("Enter ticker symbol: ").strip().upper()
            if ticker:
                stock_info = client.get_stock_info(ticker)
                if stock_info:
                    client.print_stock_info(stock_info)
        
        elif choice == "2":
            ticker = input("Enter ticker symbol: ").strip().upper()
            if ticker:
                analysis = client.get_stock_analysis(ticker)
                if analysis:
                    client.print_stock_analysis(analysis)
        
        elif choice == "3":
            tickers = client.get_available_tickers()
            if tickers:
                print(f"\nAvailable tickers ({len(tickers)}):")
                for i, ticker in enumerate(tickers, 1):
                    print(f"{i:3d}. {ticker}")
        
        elif choice == "4":
            client.health_check()
        
        elif choice == "5":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    try:
        # Run demo
        demo_api_usage()
        
        # Ask if user wants interactive mode
        response = input("\nWould you like to enter interactive mode? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            interactive_mode()
            
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\nError during demo: {e}")
        print("Make sure the API server is running: python stock_api.py") 
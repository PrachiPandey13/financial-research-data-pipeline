#!/usr/bin/env python3
"""
Startup Script for Stock Data API

This script provides an easy way to start the FastAPI server with
proper configuration and environment setup.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import psycopg2
        import pandas
        import numpy
        logger.info("✓ All required dependencies are installed")
        return True
    except ImportError as e:
        logger.error(f"✗ Missing dependency: {e}")
        logger.info("Please install dependencies with: pip install -r requirements.txt")
        return False

def check_database_connection():
    """Check if database connection can be established."""
    try:
        from database_loader import DatabaseLoader
        loader = DatabaseLoader()
        if loader.test_connection():
            logger.info("✓ Database connection successful")
            loader.close_connection()
            return True
        else:
            logger.error("✗ Database connection failed")
            return False
    except Exception as e:
        logger.error(f"✗ Database connection error: {e}")
        return False

def check_data_availability():
    """Check if there's data available in the database."""
    try:
        from database_loader import DatabaseLoader
        loader = DatabaseLoader()
        
        if not loader.test_connection():
            return False
        
        # Check if stock_prices table has data
        with loader.engine.connect() as conn:
            from sqlalchemy import text
            result = conn.execute(text("SELECT COUNT(*) FROM stock_prices"))
            count = result.scalar()
            
            if count > 0:
                logger.info(f"✓ Database has {count} stock price records")
                return True
            else:
                logger.warning("⚠ Database table exists but has no data")
                logger.info("Please run the data pipeline first:")
                logger.info("  1. python stock_data_fetcher.py")
                logger.info("  2. python data_cleaner.py")
                logger.info("  3. python database_loader.py")
                return False
                
    except Exception as e:
        logger.error(f"✗ Data availability check error: {e}")
        return False

def start_api_server(host="0.0.0.0", port=8000, reload=True):
    """Start the FastAPI server."""
    try:
        logger.info(f"🚀 Starting Stock Data API server...")
        logger.info(f"   Host: {host}")
        logger.info(f"   Port: {port}")
        logger.info(f"   Reload: {reload}")
        logger.info(f"   API Docs: http://{host}:{port}/docs")
        logger.info(f"   Health Check: http://{host}:{port}/health")
        
        # Import and run the API
        from stock_api import app
        import uvicorn
        
        uvicorn.run(
            app,
            host=host,
            port=port,
            reload=reload,
            log_level="info"
        )
        
    except KeyboardInterrupt:
        logger.info("\n🛑 API server stopped by user")
    except Exception as e:
        logger.error(f"✗ Failed to start API server: {e}")
        sys.exit(1)

def main():
    """Main function to start the API server."""
    print("🏦 Stock Data API Startup")
    print("=" * 40)
    
    # Check dependencies
    print("\n1. Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    
    # Check database connection
    print("\n2. Checking database connection...")
    if not check_database_connection():
        print("\n❌ Cannot start API without database connection.")
        print("Please ensure PostgreSQL is running and configured correctly.")
        print("Check your environment variables:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD")
        sys.exit(1)
    
    # Check data availability
    print("\n3. Checking data availability...")
    if not check_data_availability():
        print("\n⚠️  Warning: No data available in database.")
        print("The API will start but endpoints may return 404 errors.")
        print("Consider running the data pipeline first.")
        
        response = input("\nContinue anyway? (y/n): ").strip().lower()
        if response not in ['y', 'yes']:
            print("Exiting...")
            sys.exit(0)
    
    # Get server configuration
    print("\n4. Server Configuration")
    host = input(f"Host (default: 0.0.0.0): ").strip() or "0.0.0.0"
    port_input = input(f"Port (default: 8000): ").strip() or "8000"
    
    try:
        port = int(port_input)
    except ValueError:
        print("Invalid port number. Using default port 8000.")
        port = 8000
    
    reload_input = input("Enable auto-reload? (y/n, default: y): ").strip().lower()
    reload = reload_input not in ['n', 'no']
    
    # Start the server
    print("\n5. Starting API server...")
    start_api_server(host, port, reload)

if __name__ == "__main__":
    main() 
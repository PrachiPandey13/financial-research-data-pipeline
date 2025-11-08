#!/usr/bin/env python3
"""
Database Configuration Template

This file contains configuration settings for PostgreSQL database connection.
Copy this file and modify the values according to your database setup.
"""

import os

# Database connection settings
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'financial_research'),
    'username': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'password'),
}

# SQLAlchemy connection string
def get_connection_string():
    """Generate SQLAlchemy connection string from config."""
    return f"postgresql://{DB_CONFIG['username']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"

# Database table settings
TABLE_CONFIG = {
    'stock_prices': {
        'name': 'stock_prices',
        'columns': {
            'ticker': 'VARCHAR(10)',
            'date': 'DATE',
            'open': 'FLOAT',
            'high': 'FLOAT',
            'low': 'FLOAT',
            'close': 'FLOAT',
            'volume': 'BIGINT',
            'dividends': 'FLOAT',
            'stock_splits': 'FLOAT'
        },
        'primary_key': ['ticker', 'date'],
        'indexes': [
            'CREATE INDEX idx_stock_prices_ticker ON stock_prices(ticker);',
            'CREATE INDEX idx_stock_prices_date ON stock_prices(date);',
            'CREATE INDEX idx_stock_prices_ticker_date ON stock_prices(ticker, date);'
        ]
    }
}

# Example usage:
if __name__ == "__main__":
    print("Database Configuration:")
    print(f"Host: {DB_CONFIG['host']}")
    print(f"Port: {DB_CONFIG['port']}")
    print(f"Database: {DB_CONFIG['database']}")
    print(f"Username: {DB_CONFIG['username']}")
    print(f"Password: {'*' * len(DB_CONFIG['password'])}")
    print(f"\nConnection String: {get_connection_string()}")
    
    print("\nTable Configuration:")
    for table_name, table_info in TABLE_CONFIG.items():
        print(f"\nTable: {table_name}")
        print("Columns:")
        for col_name, col_type in table_info['columns'].items():
            print(f"  {col_name}: {col_type}")
        print(f"Primary Key: {', '.join(table_info['primary_key'])}") 
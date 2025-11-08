#!/usr/bin/env python3
"""
Example usage of the DatabaseLoader class

This script demonstrates how to use the DatabaseLoader to connect to PostgreSQL
and load cleaned stock data into the database.
"""

from database_loader import DatabaseLoader
import logging
import os

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO)

def example_basic_database_loading():
    """Example 1: Basic database loading with default settings"""
    print("\n=== Example 1: Basic Database Loading ===")
    
    # Initialize loader with default settings
    loader = DatabaseLoader()
    
    # Test connection first
    if loader.test_connection():
        print("✓ Database connection successful")
        
        # Load all cleaned files
        results = loader.load_all_files()
        
        # Get summary
        summary = loader.get_loading_summary(results)
        print(f"Loading Summary:")
        print(f"  Total files: {summary['total_files']}")
        print(f"  Successful: {summary['successful']}")
        print(f"  Failed: {summary['failed']}")
        print(f"  Total records: {summary['total_records']}")
        
        # Close connection
        loader.close_connection()
        return results
    else:
        print("✗ Database connection failed")
        return {}

def example_custom_connection():
    """Example 2: Using custom database connection"""
    print("\n=== Example 2: Custom Database Connection ===")
    
    # Example custom connection string
    custom_connection = "postgresql://username:password@localhost:5432/my_database"
    
    # Initialize loader with custom connection
    loader = DatabaseLoader(connection_string=custom_connection)
    
    # Test connection
    if loader.test_connection():
        print("✓ Custom connection successful")
        
        # Create tables only (don't load data in this example)
        if loader.create_tables():
            print("✓ Tables created successfully")
        
        loader.close_connection()
    else:
        print("✗ Custom connection failed")
        print("Note: This is expected if the custom database doesn't exist")

def example_single_file_loading():
    """Example 3: Load a specific file into database"""
    print("\n=== Example 3: Single File Loading ===")
    
    loader = DatabaseLoader()
    
    # Example file path (you would need to have this file)
    example_file = "cleaned_data/AAPL_cleaned_20241201.csv"
    
    if os.path.exists(example_file):
        if loader.test_connection():
            # Create tables first
            if loader.create_tables():
                # Load single file
                records_inserted = loader.load_single_file(example_file)
                if records_inserted > 0:
                    print(f"✓ Successfully inserted {records_inserted} records from {example_file}")
                else:
                    print(f"✗ Failed to insert records from {example_file}")
            else:
                print("✗ Failed to create database tables")
        else:
            print("✗ Database connection failed")
        
        loader.close_connection()
    else:
        print("Example file not found. Run the data cleaner first to generate cleaned data.")

def example_database_schema():
    """Example 4: Show database schema information"""
    print("\n=== Example 4: Database Schema Information ===")
    
    loader = DatabaseLoader()
    
    # Show the StockPrice model definition
    print("StockPrice table schema:")
    print(f"  Table name: {loader.StockPrice.__tablename__}")
    print("  Columns:")
    
    for column in loader.StockPrice.__table__.columns:
        nullable = "NULL" if column.nullable else "NOT NULL"
        primary_key = " (PRIMARY KEY)" if column.primary_key else ""
        print(f"    {column.name}: {column.type} {nullable}{primary_key}")
    
    print(f"\nComposite primary key: ticker + date")
    print("This ensures no duplicate data for the same ticker on the same date")

def example_environment_variables():
    """Example 5: Using environment variables for database connection"""
    print("\n=== Example 5: Environment Variables Setup ===")
    
    print("You can set these environment variables for database connection:")
    print("  DB_HOST=localhost")
    print("  DB_PORT=5432")
    print("  DB_NAME=financial_research")
    print("  DB_USER=postgres")
    print("  DB_PASSWORD=your_password")
    
    print("\nOr set them in your shell:")
    print("  export DB_HOST=localhost")
    print("  export DB_PORT=5432")
    print("  export DB_NAME=financial_research")
    print("  export DB_USER=postgres")
    print("  export DB_PASSWORD=your_password")
    
    print("\nThe DatabaseLoader will automatically use these values if no")
    print("custom connection string is provided.")

if __name__ == "__main__":
    print("Database Loader Examples")
    print("=" * 50)
    
    try:
        # Run examples
        example_basic_database_loading()
        example_custom_connection()
        example_single_file_loading()
        example_database_schema()
        example_environment_variables()
        
        print("\n" + "=" * 50)
        print("All examples completed successfully!")
        print("\nTo use the database loader:")
        print("1. First run: python stock_data_fetcher.py")
        print("2. Then run: python data_cleaner.py")
        print("3. Finally run: python database_loader.py")
        print("\nMake sure PostgreSQL is running and accessible!")
        
    except Exception as e:
        print(f"Error running examples: {e}")
        print("Make sure you have:")
        print("1. Installed dependencies: pip install -r requirements.txt")
        print("2. PostgreSQL running and accessible")
        print("3. Generated cleaned data: python data_cleaner.py") 
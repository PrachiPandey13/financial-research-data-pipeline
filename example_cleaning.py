#!/usr/bin/env python3
"""
Example usage of the DataCleaner class

This script demonstrates how to use the DataCleaner to clean
raw stock data CSV files.
"""

from data_cleaner import DataCleaner
import logging
import os

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO)

def example_basic_cleaning():
    """Example 1: Basic cleaning with default settings"""
    print("\n=== Example 1: Basic Data Cleaning ===")
    
    # Initialize cleaner with default folders
    cleaner = DataCleaner()
    
    # Process all files in raw_data folder
    results = cleaner.process_all_files()
    
    # Get summary
    summary = cleaner.get_cleaning_summary(results)
    
    print(f"Cleaning Summary:")
    print(f"  Total files: {summary['total_files']}")
    print(f"  Successful: {summary['successful']}")
    print(f"  Failed: {summary['failed']}")
    print(f"  Success rate: {summary['success_rate']:.1f}%")
    
    return results

def example_custom_folders():
    """Example 2: Using custom folder names"""
    print("\n=== Example 2: Custom Folder Names ===")
    
    # Use custom folder names
    cleaner = DataCleaner(
        raw_data_folder="custom_raw_data",
        cleaned_data_folder="custom_cleaned_data"
    )
    
    # Process files
    results = cleaner.process_all_files()
    
    print(f"Processed files using custom folders:")
    for original, cleaned in results.items():
        if cleaned:
            print(f"  ✓ {original} → {cleaned}")
        else:
            print(f"  ✗ {original} → Failed")
    
    return results

def example_single_file_cleaning():
    """Example 3: Clean a specific file"""
    print("\n=== Example 3: Single File Cleaning ===")
    
    cleaner = DataCleaner()
    
    # Example file path (you would need to have this file)
    example_file = "raw_data/AAPL_20241201.csv"
    
    if cleaner.raw_data_folder and os.path.exists(example_file):
        cleaned_path = cleaner.process_single_file(example_file)
        if cleaned_path:
            print(f"Successfully cleaned: {cleaned_path}")
        else:
            print("Failed to clean the file")
    else:
        print("Example file not found. Run the stock fetcher first to generate data.")

def example_data_quality_check():
    """Example 4: Check data quality before and after cleaning"""
    print("\n=== Example 4: Data Quality Check ===")
    
    import pandas as pd
    
    cleaner = DataCleaner()
    
    # Check if we have any raw data files
    import glob
    csv_files = glob.glob(os.path.join(cleaner.raw_data_folder, "*.csv"))
    
    if not csv_files:
        print("No raw data files found. Run the stock fetcher first.")
        return
    
    # Take the first file as an example
    sample_file = csv_files[0]
    print(f"Analyzing sample file: {os.path.basename(sample_file)}")
    
    # Read raw data
    raw_df = pd.read_csv(sample_file, index_col=0)
    raw_df = raw_df.reset_index()
    
    print(f"\nRaw data info:")
    print(f"  Shape: {raw_df.shape}")
    print(f"  Columns: {list(raw_df.columns)}")
    print(f"  Null values: {raw_df.isnull().sum().sum()}")
    print(f"  Data types:\n{raw_df.dtypes}")
    
    # Clean the data
    cleaned_df = cleaner.clean_data(raw_df)
    cleaned_df = cleaner.normalize_column_names(cleaned_df)
    
    print(f"\nCleaned data info:")
    print(f"  Shape: {cleaned_df.shape}")
    print(f"  Columns: {list(cleaned_df.columns)}")
    print(f"  Null values: {cleaned_df.isnull().sum().sum()}")
    print(f"  Data types:\n{cleaned_df.dtypes}")
    
    # Show sample of cleaned data
    if not cleaned_df.empty:
        print(f"\nSample of cleaned data:")
        print(cleaned_df.head())

if __name__ == "__main__":
    print("Data Cleaner Examples")
    print("=" * 50)
    
    try:
        # Run examples
        example_basic_cleaning()
        example_custom_folders()
        example_single_file_cleaning()
        example_data_quality_check()
        
        print("\n" + "=" * 50)
        print("All examples completed successfully!")
        print("\nTo use the data cleaner:")
        print("1. First run: python stock_data_fetcher.py")
        print("2. Then run: python data_cleaner.py")
        
    except Exception as e:
        print(f"Error running examples: {e}")
        print("Make sure you have:")
        print("1. Installed dependencies: pip install -r requirements.txt")
        print("2. Generated raw data: python stock_data_fetcher.py") 
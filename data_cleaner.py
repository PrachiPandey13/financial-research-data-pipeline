#!/usr/bin/env python3
"""
Data Cleaner

This script reads raw CSV files from the "raw_data" folder, cleans the data by removing
null values and normalizing column names, then saves the cleaned data to a "cleaned_data" folder.
"""

import pandas as pd
import os
import glob
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataCleaner:
    def __init__(self, raw_data_folder="raw_data", cleaned_data_folder="cleaned_data"):
        """
        Initialize the DataCleaner.
        
        Args:
            raw_data_folder (str): Folder containing raw CSV files
            cleaned_data_folder (str): Folder to store cleaned CSV files
        """
        self.raw_data_folder = raw_data_folder
        self.cleaned_data_folder = cleaned_data_folder
        self.create_cleaned_data_folder()
    
    def create_cleaned_data_folder(self):
        """Create the cleaned_data folder if it doesn't exist."""
        if not os.path.exists(self.cleaned_data_folder):
            os.makedirs(self.cleaned_data_folder)
            logger.info(f"Created folder: {self.cleaned_data_folder}")
    
    def normalize_column_names(self, df):
        """
        Normalize column names to standard format.
        
        Args:
            df (pandas.DataFrame): DataFrame with original column names
        
        Returns:
            pandas.DataFrame: DataFrame with normalized column names
        """
        # Define column name mapping
        column_mapping = {
            'Date': 'date',
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
            'Volume': 'volume',
            'Dividends': 'dividends',
            'Stock Splits': 'stock_splits'
        }
        
        # Rename columns that exist in the DataFrame
        existing_columns = {col: column_mapping[col] for col in df.columns if col in column_mapping}
        df = df.rename(columns=existing_columns)
        
        logger.info(f"Normalized column names: {list(df.columns)}")
        return df
    
    def clean_data(self, df):
        """
        Clean the DataFrame by removing null values and handling data types.
        
        Args:
            df (pandas.DataFrame): Raw DataFrame
        
        Returns:
            pandas.DataFrame: Cleaned DataFrame
        """
        # Store original row count
        original_count = len(df)
        
        # Remove rows with null values in essential columns
        essential_columns = ['open', 'high', 'low', 'close', 'volume']
        existing_essential = [col for col in essential_columns if col in df.columns]
        
        if existing_essential:
            df = df.dropna(subset=existing_essential)
            logger.info(f"Removed rows with null values in essential columns: {existing_essential}")
        
        # Handle date column
        if 'date' in df.columns:
            # Ensure date column is datetime type
            df['date'] = pd.to_datetime(df['date'])
            # Sort by date
            df = df.sort_values('date')
            logger.info("Converted date column to datetime and sorted by date")
        
        # Convert numeric columns to appropriate types
        numeric_columns = ['open', 'high', 'low', 'close', 'volume']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Remove any remaining rows with null values after type conversion
        df = df.dropna()
        
        # Log cleaning results
        final_count = len(df)
        removed_count = original_count - final_count
        
        if removed_count > 0:
            logger.info(f"Cleaning complete: Removed {removed_count} rows ({removed_count/original_count*100:.1f}%)")
        else:
            logger.info("No rows were removed during cleaning")
        
        logger.info(f"Final dataset: {final_count} rows")
        
        return df
    
    def process_single_file(self, file_path):
        """
        Process a single CSV file: read, clean, and save.
        
        Args:
            file_path (str): Path to the raw CSV file
        
        Returns:
            str: Path to the cleaned CSV file or None if error occurs
        """
        try:
            # Extract filename and ticker
            filename = os.path.basename(file_path)
            ticker = filename.split('_')[0]
            
            logger.info(f"Processing file: {filename}")
            
            # Read the CSV file
            df = pd.read_csv(file_path, index_col=0)
            
            # Reset index to make Date a regular column
            df = df.reset_index()
            
            # Clean the data
            df_cleaned = self.clean_data(df)
            
            # Normalize column names
            df_cleaned = self.normalize_column_names(df_cleaned)
            
            if df_cleaned.empty:
                logger.warning(f"No data remaining after cleaning for {filename}")
                return None
            
            # Generate cleaned filename
            cleaned_filename = f"{ticker}_cleaned_{datetime.now().strftime('%Y%m%d')}.csv"
            cleaned_filepath = os.path.join(self.cleaned_data_folder, cleaned_filename)
            
            # Save cleaned data
            df_cleaned.to_csv(cleaned_filepath, index=False)
            logger.info(f"Saved cleaned data to: {cleaned_filepath}")
            
            return cleaned_filepath
            
        except Exception as e:
            logger.error(f"Error processing {file_path}: {str(e)}")
            return None
    
    def process_all_files(self):
        """
        Process all CSV files in the raw_data folder.
        
        Returns:
            dict: Dictionary mapping original files to cleaned file paths
        """
        # Check if raw_data folder exists
        if not os.path.exists(self.raw_data_folder):
            logger.error(f"Raw data folder not found: {self.raw_data_folder}")
            return {}
        
        # Find all CSV files
        csv_pattern = os.path.join(self.raw_data_folder, "*.csv")
        csv_files = glob.glob(csv_pattern)
        
        if not csv_files:
            logger.warning(f"No CSV files found in {self.raw_data_folder}")
            return {}
        
        logger.info(f"Found {len(csv_files)} CSV files to process")
        
        results = {}
        
        for file_path in csv_files:
            cleaned_path = self.process_single_file(file_path)
            results[file_path] = cleaned_path
        
        return results
    
    def get_cleaning_summary(self, results):
        """
        Generate a summary of the cleaning process.
        
        Args:
            results (dict): Results from process_all_files()
        
        Returns:
            dict: Summary statistics
        """
        total_files = len(results)
        successful = sum(1 for path in results.values() if path is not None)
        failed = total_files - successful
        
        summary = {
            'total_files': total_files,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / total_files * 100) if total_files > 0 else 0
        }
        
        return summary

def main():
    """Main function to run the data cleaner."""
    
    logger.info("Starting data cleaning process...")
    
    # Initialize cleaner
    cleaner = DataCleaner()
    
    # Process all files
    results = cleaner.process_all_files()
    
    # Generate summary
    summary = cleaner.get_cleaning_summary(results)
    
    # Print summary
    logger.info("\n" + "="*50)
    logger.info("CLEANING SUMMARY")
    logger.info("="*50)
    logger.info(f"Total files processed: {summary['total_files']}")
    logger.info(f"Successfully cleaned: {summary['successful']}")
    logger.info(f"Failed: {summary['failed']}")
    logger.info(f"Success rate: {summary['success_rate']:.1f}%")
    logger.info("="*50)
    
    # Print detailed results
    logger.info("\nDetailed Results:")
    for original_file, cleaned_file in results.items():
        if cleaned_file:
            logger.info(f"✓ {os.path.basename(original_file)} → {os.path.basename(cleaned_file)}")
        else:
            logger.error(f"✗ {os.path.basename(original_file)} → Failed")

if __name__ == "__main__":
    main() 
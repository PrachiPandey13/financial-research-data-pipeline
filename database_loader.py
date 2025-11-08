#!/usr/bin/env python3
"""
Database Loader

This script connects to a PostgreSQL database using SQLAlchemy, creates a stock_prices table,
and loads cleaned stock data from the cleaned_data folder.
"""

import pandas as pd
import os
import glob
import logging
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Date, Float, BigInteger, MetaData, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
import psycopg2

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DatabaseLoader:
    def __init__(self, connection_string=None, cleaned_data_folder="cleaned_data"):
        """
        Initialize the DatabaseLoader.
        
        Args:
            connection_string (str): SQLAlchemy connection string for PostgreSQL
            cleaned_data_folder (str): Folder containing cleaned CSV files
        """
        self.cleaned_data_folder = cleaned_data_folder
        self.connection_string = connection_string or self._get_default_connection()
        self.engine = None
        self.Session = None
        self.Base = declarative_base()
        
        # Define the StockPrice model
        self._define_stock_price_model()
    
    def _get_default_connection(self):
        """Get default PostgreSQL connection string from environment variables."""
        host = os.getenv('DB_HOST', 'localhost')
        port = os.getenv('DB_PORT', '5432')
        database = os.getenv('DB_NAME', 'financial_research')
        username = os.getenv('DB_USER', 'postgres')
        password = os.getenv('DB_PASSWORD', 'password')
        
        return f"postgresql://{username}:{password}@{host}:{port}/{database}"
    
    def _define_stock_price_model(self):
        """Define the StockPrice SQLAlchemy model."""
        class StockPrice(self.Base):
            __tablename__ = 'stock_prices'
            
            # Composite primary key of ticker and date
            ticker = Column(String(10), primary_key=True)
            date = Column(Date, primary_key=True)
            open = Column(Float, nullable=False)
            high = Column(Float, nullable=False)
            low = Column(Float, nullable=False)
            close = Column(Float, nullable=False)
            volume = Column(BigInteger, nullable=False)
            dividends = Column(Float, default=0.0)
            stock_splits = Column(Float, default=0.0)
            
            def __repr__(self):
                return f"<StockPrice(ticker='{self.ticker}', date='{self.date}', close={self.close})>"
        
        self.StockPrice = StockPrice
    
    def test_connection(self):
        """Test the database connection."""
        try:
            # Test with psycopg2 for better error messages
            conn_params = self._parse_connection_string()
            conn = psycopg2.connect(**conn_params)
            conn.close()
            logger.info("Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False
    
    def _parse_connection_string(self):
        """Parse SQLAlchemy connection string to psycopg2 parameters."""
        # Remove postgresql:// prefix
        conn_str = self.connection_string.replace('postgresql://', '')
        
        # Split into user:pass@host:port/database
        if '@' in conn_str:
            auth_part, rest = conn_str.split('@')
            user_pass = auth_part.split(':')
            username = user_pass[0]
            password = ':'.join(user_pass[1:]) if len(user_pass) > 2 else user_pass[1]
            
            if ':' in rest:
                host_port, database = rest.split('/')
                host, port = host_port.split(':')
            else:
                host = rest.split('/')[0]
                port = '5432'
                database = rest.split('/')[1]
        else:
            # Handle case without authentication
            username = None
            password = None
            if ':' in conn_str:
                host, rest = conn_str.split(':')
                if '/' in rest:
                    port, database = rest.split('/')
                else:
                    port = rest
                    database = 'postgres'
            else:
                host = conn_str.split('/')[0]
                port = '5432'
                database = conn_str.split('/')[1]
        
        return {
            'host': host,
            'port': port,
            'database': database,
            'user': username,
            'password': password
        }
    
    def create_engine(self):
        """Create SQLAlchemy engine."""
        try:
            self.engine = create_engine(self.connection_string)
            logger.info("SQLAlchemy engine created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create SQLAlchemy engine: {str(e)}")
            return False
    
    def create_tables(self):
        """Create all tables defined in the models."""
        try:
            if not self.engine:
                if not self.create_engine():
                    return False
            
            # Create all tables
            self.Base.metadata.create_all(self.engine)
            logger.info("Database tables created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create tables: {str(e)}")
            return False
    
    def create_session(self):
        """Create a database session."""
        try:
            if not self.engine:
                if not self.create_engine():
                    return False
            
            Session = sessionmaker(bind=self.engine)
            self.Session = Session
            logger.info("Database session created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create session: {str(e)}")
            return False
    
    def load_single_file(self, file_path):
        """
        Load data from a single cleaned CSV file into the database.
        
        Args:
            file_path (str): Path to the cleaned CSV file
        
        Returns:
            int: Number of records inserted or -1 if error
        """
        try:
            # Extract ticker from filename
            filename = os.path.basename(file_path)
            ticker = filename.split('_')[0]
            
            logger.info(f"Loading data for {ticker} from {filename}")
            
            # Read the cleaned CSV file
            df = pd.read_csv(file_path)
            
            # Ensure required columns exist
            required_columns = ['date', 'open', 'high', 'low', 'close', 'volume']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                logger.error(f"Missing required columns for {ticker}: {missing_columns}")
                return -1
            
            # Convert date column to datetime
            df['date'] = pd.to_datetime(df['date']).dt.date
            
            # Handle optional columns with defaults
            if 'dividends' not in df.columns:
                df['dividends'] = 0.0
            if 'stock_splits' not in df.columns:
                df['stock_splits'] = 0.0
            
            # Create session
            if not self.Session:
                if not self.create_session():
                    return -1
            
            session = self.Session()
            records_inserted = 0
            
            try:
                # Insert data row by row
                for _, row in df.iterrows():
                    stock_price = self.StockPrice(
                        ticker=ticker,
                        date=row['date'],
                        open=float(row['open']),
                        high=float(row['high']),
                        low=float(row['low']),
                        close=float(row['close']),
                        volume=int(row['volume']),
                        dividends=float(row['dividends']),
                        stock_splits=float(row['stock_splits'])
                    )
                    
                    session.add(stock_price)
                    records_inserted += 1
                
                # Commit the transaction
                session.commit()
                logger.info(f"Successfully inserted {records_inserted} records for {ticker}")
                
            except SQLAlchemyError as e:
                session.rollback()
                logger.error(f"Database error while inserting {ticker} data: {str(e)}")
                return -1
            finally:
                session.close()
            
            return records_inserted
            
        except Exception as e:
            logger.error(f"Error loading {file_path}: {str(e)}")
            return -1
    
    def load_all_files(self):
        """
        Load all cleaned CSV files into the database.
        
        Returns:
            dict: Dictionary mapping files to their insertion results
        """
        # Check if cleaned_data folder exists
        if not os.path.exists(self.cleaned_data_folder):
            logger.error(f"Cleaned data folder not found: {self.cleaned_data_folder}")
            return {}
        
        # Find all cleaned CSV files
        csv_pattern = os.path.join(self.cleaned_data_folder, "*_cleaned_*.csv")
        csv_files = glob.glob(csv_pattern)
        
        if not csv_files:
            logger.warning(f"No cleaned CSV files found in {self.cleaned_data_folder}")
            return {}
        
        logger.info(f"Found {len(csv_files)} cleaned CSV files to load")
        
        # Test connection first
        if not self.test_connection():
            logger.error("Database connection failed. Cannot proceed with data loading.")
            return {}
        
        # Create tables if they don't exist
        if not self.create_tables():
            logger.error("Failed to create database tables. Cannot proceed with data loading.")
            return {}
        
        results = {}
        
        for file_path in csv_files:
            records_inserted = self.load_single_file(file_path)
            results[file_path] = records_inserted
        
        return results
    
    def get_loading_summary(self, results):
        """
        Generate a summary of the data loading process.
        
        Args:
            results (dict): Results from load_all_files()
        
        Returns:
            dict: Summary statistics
        """
        total_files = len(results)
        successful = sum(1 for result in results.values() if result > 0)
        failed = sum(1 for result in results.values() if result == -1)
        total_records = sum(result for result in results.values() if result > 0)
        
        summary = {
            'total_files': total_files,
            'successful': successful,
            'failed': failed,
            'total_records': total_records,
            'success_rate': (successful / total_files * 100) if total_files > 0 else 0
        }
        
        return summary
    
    def close_connection(self):
        """Close the database connection."""
        if self.engine:
            self.engine.dispose()
            logger.info("Database connection closed")

def main():
    """Main function to run the database loader."""
    
    logger.info("Starting database loading process...")
    
    # Initialize loader
    loader = DatabaseLoader()
    
    # Load all files
    results = loader.load_all_files()
    
    # Generate summary
    summary = loader.get_loading_summary(results)
    
    # Print summary
    logger.info("\n" + "="*50)
    logger.info("DATABASE LOADING SUMMARY")
    logger.info("="*50)
    logger.info(f"Total files processed: {summary['total_files']}")
    logger.info(f"Successfully loaded: {summary['successful']}")
    logger.info(f"Failed: {summary['failed']}")
    logger.info(f"Total records inserted: {summary['total_records']}")
    logger.info(f"Success rate: {summary['success_rate']:.1f}%")
    logger.info("="*50)
    
    # Print detailed results
    logger.info("\nDetailed Results:")
    for file_path, result in results.items():
        if result > 0:
            logger.info(f"✓ {os.path.basename(file_path)} → {result} records inserted")
        elif result == -1:
            logger.error(f"✗ {os.path.basename(file_path)} → Failed")
        else:
            logger.warning(f"⚠ {os.path.basename(file_path)} → No records inserted")
    
    # Close connection
    loader.close_connection()

if __name__ == "__main__":
    main() 
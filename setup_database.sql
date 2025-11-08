-- PostgreSQL Database Setup Script for Financial Research Data Pipeline
-- Run this script in your PostgreSQL database to create the necessary tables

-- Create database (run this as superuser if database doesn't exist)
-- CREATE DATABASE financial_research;

-- Connect to the financial_research database
-- \c financial_research;

-- Create stock_prices table
CREATE TABLE IF NOT EXISTS stock_prices (
    ticker VARCHAR(10) NOT NULL,
    date DATE NOT NULL,
    open FLOAT NOT NULL,
    high FLOAT NOT NULL,
    low FLOAT NOT NULL,
    close FLOAT NOT NULL,
    volume BIGINT NOT NULL,
    dividends FLOAT DEFAULT 0.0,
    stock_splits FLOAT DEFAULT 0.0,
    
    -- Composite primary key ensures no duplicate data for same ticker on same date
    PRIMARY KEY (ticker, date)
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_stock_prices_ticker ON stock_prices(ticker);
CREATE INDEX IF NOT EXISTS idx_stock_prices_date ON stock_prices(date);
CREATE INDEX IF NOT EXISTS idx_stock_prices_ticker_date ON stock_prices(ticker, date);

-- Create index on close price for price-based queries
CREATE INDEX IF NOT EXISTS idx_stock_prices_close ON stock_prices(close);

-- Create index on volume for volume-based analysis
CREATE INDEX IF NOT EXISTS idx_stock_prices_volume ON stock_prices(volume);

-- Add comments to table and columns for documentation
COMMENT ON TABLE stock_prices IS 'Daily stock price data for financial research and analysis';
COMMENT ON COLUMN stock_prices.ticker IS 'Stock ticker symbol (e.g., AAPL, MSFT)';
COMMENT ON COLUMN stock_prices.date IS 'Trading date';
COMMENT ON COLUMN stock_prices.open IS 'Opening price for the trading day';
COMMENT ON COLUMN stock_prices.high IS 'Highest price during the trading day';
COMMENT ON COLUMN stock_prices.low IS 'Lowest price during the trading day';
COMMENT ON COLUMN stock_prices.close IS 'Closing price for the trading day';
COMMENT ON COLUMN stock_prices.volume IS 'Trading volume for the day';
COMMENT ON COLUMN stock_prices.dividends IS 'Dividend amount paid on this date';
COMMENT ON COLUMN stock_prices.stock_splits IS 'Stock split ratio on this date';

-- Verify table creation
\d stock_prices

-- Show table statistics
SELECT 
    schemaname,
    tablename,
    attname,
    n_distinct,
    correlation
FROM pg_stats 
WHERE tablename = 'stock_prices';

-- Example queries to test the table
-- SELECT COUNT(*) FROM stock_prices;
-- SELECT DISTINCT ticker FROM stock_prices;
-- SELECT MIN(date), MAX(date) FROM stock_prices; 
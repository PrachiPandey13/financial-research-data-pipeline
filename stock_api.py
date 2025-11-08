#!/usr/bin/env python3
"""
Stock Data API

FastAPI application that provides REST endpoints for stock data retrieval and analysis.
Integrates with PostgreSQL database to serve stock information and calculated metrics.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
import numpy as np
import logging
import os
import json
import redis
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
from fastapi.security import OAuth2PasswordRequestForm
from auth import create_access_token, verify_access_token, get_current_user

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models for API responses
class StockInfo(BaseModel):
    ticker: str
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    dividends: float
    stock_splits: float

class StockAnalysis(BaseModel):
    ticker: str
    latest_close: float
    moving_average_20: float
    volatility_20: float
    price_change_1d: float
    price_change_5d: float
    price_change_20d: float
    volume_avg_20: int
    high_20d: float
    low_20d: float
    last_updated: str

class ErrorResponse(BaseModel):
    error: str
    message: str
    ticker: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

# FastAPI app initialization
app = FastAPI(
    title="Stock Data API",
    description="API for retrieving stock data and performing financial analysis",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Redis cache manager
class CacheManager:
    def __init__(self):
        self.client: Optional[redis.Redis] = None
        self._initialize_cache()

    def _initialize_cache(self):
        try:
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
            self.client = redis.Redis.from_url(redis_url, decode_responses=True)
            # Test connection
            self.client.ping()
            logger.info("Connected to Redis cache")
        except Exception as e:
            self.client = None
            logger.warning(f"Redis cache unavailable: {e}")

    def get_json(self, key: str) -> Optional[dict]:
        if not self.client:
            return None
        try:
            value = self.client.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            logger.warning(f"Redis GET failed for {key}: {e}")
            return None

    def set_json(self, key: str, value: dict, ex_seconds: int = 300) -> None:
        if not self.client:
            return
        try:
            self.client.set(key, json.dumps(value), ex=ex_seconds)
        except Exception as e:
            logger.warning(f"Redis SET failed for {key}: {e}")

cache_manager = CacheManager()


def authenticate_user(username: str, password: str) -> Optional[Dict[str, str]]:
    """Simple username/password check using environment variables.
    Set ADMIN_USER and ADMIN_PASSWORD for production. Defaults to admin/admin for dev."""
    expected_user = os.getenv("ADMIN_USER", "admin")
    expected_pass = os.getenv("ADMIN_PASSWORD", "admin")
    if username == expected_user and password == expected_pass:
        return {"username": username}
    return None

class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self):
        self.engine = None
        self.SessionLocal = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database connection."""
        try:
            # Get database configuration from environment variables
            host = os.getenv('DB_HOST', 'localhost')
            port = os.getenv('DB_PORT', '5432')
            database = os.getenv('DB_NAME', 'financial_research')
            username = os.getenv('DB_USER', 'postgres')
            password = os.getenv('DB_PASSWORD', 'password')
            
            connection_string = f"postgresql://{username}:{password}@{host}:{port}/{database}"
            
            self.engine = create_engine(connection_string)
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            logger.info("Database connection established successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise
    
    def get_session(self):
        """Get database session."""
        if not self.SessionLocal:
            raise HTTPException(status_code=500, detail="Database not initialized")
        
        session = self.SessionLocal()
        try:
            yield session
        finally:
            session.close()
    
    def check_ticker_exists(self, ticker: str) -> bool:
        """Check if a ticker exists in the database."""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(
                    text("SELECT COUNT(*) FROM stock_prices WHERE ticker = :ticker"),
                    {"ticker": ticker.upper()}
                )
                count = result.scalar()
                return count > 0
        except Exception as e:
            logger.error(f"Error checking ticker existence: {str(e)}")
            return False

# Initialize database manager
db_manager = DatabaseManager()

def get_db():
    """Dependency to get database session."""
    return db_manager.get_session()

@app.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Authenticate a user and return a JWT access token."""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    token = create_access_token({"sub": user["username"]})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Stock Data API",
        "version": "1.0.0",
        "endpoints": {
            "login": "/login",
            "stocks": "/stocks/{ticker}",
            "analysis": "/analysis/{ticker}",
            "docs": "/docs"
        }
    }

@app.get("/stocks/{ticker}", response_model=StockInfo, responses={404: {"model": ErrorResponse}})
async def get_stock_info(ticker: str, current_user: dict = Depends(get_current_user)):
    """
    Get the latest stock information for a specific ticker.
    
    Args:
        ticker: Stock ticker symbol (e.g., AAPL, MSFT)
    
    Returns:
        Latest stock price and volume information
    
    Raises:
        HTTPException: If ticker not found or database error occurs
    """
    cache_key = f"stocks:{ticker.upper()}:latest:v1"
    # Try cache first
    cached = cache_manager.get_json(cache_key)
    if cached:
        logger.info(f"Cache hit for {cache_key}")
        return cached

    try:
        # Check if ticker exists
        if not db_manager.check_ticker_exists(ticker):
            raise HTTPException(
                status_code=404,
                detail=f"Ticker '{ticker.upper()}' not found in database"
            )
        
        # Get latest stock data
        with db_manager.engine.connect() as conn:
            query = text("""
                SELECT ticker, date, open, high, low, close, volume, dividends, stock_splits
                FROM stock_prices 
                WHERE ticker = :ticker 
                ORDER BY date DESC 
                LIMIT 1
            """)
            
            result = conn.execute(query, {"ticker": ticker.upper()})
            row = result.fetchone()
            
            if not row:
                raise HTTPException(
                    status_code=404,
                    detail=f"No data found for ticker '{ticker.upper()}'"
                )
            
            # Convert to StockInfo model
            stock_info = StockInfo(
                ticker=row.ticker,
                date=row.date.strftime('%Y-%m-%d'),
                open=float(row.open),
                high=float(row.high),
                low=float(row.low),
                close=float(row.close),
                volume=int(row.volume),
                dividends=float(row.dividends or 0.0),
                stock_splits=float(row.stock_splits or 0.0)
            )
            response_dict = stock_info.dict()
            # Store in cache for 5 minutes
            cache_manager.set_json(cache_key, response_dict, ex_seconds=300)
            logger.info(f"Retrieved stock info for {ticker.upper()} (cached)")
            return response_dict
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving stock info for {ticker}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error while retrieving stock data for {ticker}"
        )

@app.get("/analysis/{ticker}", response_model=StockAnalysis, responses={404: {"model": ErrorResponse}})
async def get_stock_analysis(ticker: str, current_user: dict = Depends(get_current_user)):
    """
    Get comprehensive stock analysis including moving averages and volatility.
    
    Args:
        ticker: Stock ticker symbol (e.g., AAPL, MSFT)
    
    Returns:
        Stock analysis with technical indicators and metrics
    
    Raises:
        HTTPException: If ticker not found or insufficient data for analysis
    """
    cache_key = f"analysis:{ticker.upper()}:v1"
    cached = cache_manager.get_json(cache_key)
    if cached:
        logger.info(f"Cache hit for {cache_key}")
        return cached

    try:
        # Check if ticker exists
        if not db_manager.check_ticker_exists(ticker):
            raise HTTPException(
                status_code=404,
                detail=f"Ticker '{ticker.upper()}' not found in database"
            )
        
        # Get stock data for analysis (last 30 days for 20-day calculations)
        with db_manager.engine.connect() as conn:
            query = text("""
                SELECT date, open, high, low, close, volume
                FROM stock_prices 
                WHERE ticker = :ticker 
                ORDER BY date DESC 
                LIMIT 30
            """)
            
            result = conn.execute(query, {"ticker": ticker.upper()})
            rows = result.fetchall()
            
            if len(rows) < 20:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient data for {ticker.upper()}. Need at least 20 days of data, got {len(rows)} days."
                )
            
            # Convert to DataFrame for analysis
            df = pd.DataFrame(rows, columns=['date', 'open', 'high', 'low', 'close', 'volume'])
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            # Calculate metrics
            latest_close = float(df.iloc[-1]['close'])
            
            # 20-day moving average
            moving_average_20 = float(df['close'].tail(20).mean())
            
            # 20-day volatility (standard deviation of returns)
            returns = df['close'].pct_change().dropna()
            volatility_20 = float(returns.tail(20).std() * np.sqrt(252))  # Annualized
            
            # Price changes
            if len(df) >= 2:
                price_change_1d = float((df.iloc[-1]['close'] - df.iloc[-2]['close']) / df.iloc[-2]['close'] * 100)
            else:
                price_change_1d = 0.0
            
            if len(df) >= 6:
                price_change_5d = float((df.iloc[-1]['close'] - df.iloc[-6]['close']) / df.iloc[-6]['close'] * 100)
            else:
                price_change_5d = 0.0
            
            if len(df) >= 21:
                price_change_20d = float((df.iloc[-1]['close'] - df.iloc[-21]['close']) / df.iloc[-21]['close'] * 100)
            else:
                price_change_20d = 0.0
            
            # Volume and price ranges
            volume_avg_20 = int(df['volume'].tail(20).mean())
            high_20d = float(df['high'].tail(20).max())
            low_20d = float(df['low'].tail(20).min())
            
            # Create analysis response
            analysis = StockAnalysis(
                ticker=ticker.upper(),
                latest_close=latest_close,
                moving_average_20=moving_average_20,
                volatility_20=volatility_20,
                price_change_1d=price_change_1d,
                price_change_5d=price_change_5d,
                price_change_20d=price_change_20d,
                volume_avg_20=volume_avg_20,
                high_20d=high_20d,
                low_20d=low_20d,
                last_updated=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )
            response_dict = analysis.dict()
            cache_manager.set_json(cache_key, response_dict, ex_seconds=300)
            logger.info(f"Generated analysis for {ticker.upper()} (cached)")
            return response_dict
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating analysis for {ticker}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error while generating analysis for {ticker}"
        )

@app.get("/stocks", response_model=List[str])
async def get_available_tickers():
    """
    Get list of all available tickers in the database.
    
    Returns:
        List of available stock ticker symbols
    """
    try:
        with db_manager.engine.connect() as conn:
            query = text("SELECT DISTINCT ticker FROM stock_prices ORDER BY ticker")
            result = conn.execute(query)
            tickers = [row.ticker for row in result.fetchall()]
            
            logger.info(f"Retrieved {len(tickers)} available tickers")
            return tickers
            
    except Exception as e:
        logger.error(f"Error retrieving available tickers: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error while retrieving available tickers"
        )

@app.get("/health")
async def health_check():
    """Health check endpoint to verify API and database status."""
    try:
        # Test database connection
        with db_manager.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="Service unhealthy - database connection failed"
        )

if __name__ == "__main__":
    import uvicorn
    
    # Run the API server
    uvicorn.run(
        "stock_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 
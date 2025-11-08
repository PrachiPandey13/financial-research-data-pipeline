#!/usr/bin/env python3
"""
Authentication Utilities using JWT (PyJWT)

This module provides helper functions to create and verify JWT access tokens
and a FastAPI dependency to retrieve the current user from the Authorization header.

Environment variables:
- JWT_SECRET_KEY: Secret key to sign JWTs (default: 'change_me')
- JWT_ALGORITHM: JWT signing algorithm (default: 'HS256')
- ACCESS_TOKEN_EXPIRE_MINUTES: Token expiry in minutes (default: 60)
"""

import os
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

import jwt  # PyJWT
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

# Configuration
SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "change_me")
ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token with optional expiration.

    Args:
        data: Claims to include in the token (e.g., {"sub": username}).
        expires_delta: Optional timedelta for token expiry. Defaults to ACCESS_TOKEN_EXPIRE_MINUTES.

    Returns:
        Encoded JWT as a string.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token


def verify_access_token(token: str) -> Dict[str, Any]:
    """
    Verify a JWT access token and return its payload.

    Args:
        token: JWT token string from the Authorization header.

    Returns:
        Decoded token payload as a dictionary.

    Raises:
        HTTPException(401): If token is invalid or expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if not isinstance(payload, dict):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict[str, Any]:
    """
    FastAPI dependency that returns the current user (decoded token payload).

    Args:
        token: Automatically extracted Bearer token via OAuth2PasswordBearer.

    Returns:
        Decoded token payload (should contain at least a 'sub' claim).

    Raises:
        HTTPException(401): If token is invalid, expired, or 'sub' missing.
    """
    payload = verify_access_token(token)
    subject = payload.get("sub")
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token subject missing",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload 
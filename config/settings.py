"""
Configuration settings for the E-commerce Cart API
"""
import os
from typing import Optional

class Settings:
    """Application settings"""
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./ecommerce_cart.db")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "E-commerce Cart API"
    
    # CORS
    BACKEND_CORS_ORIGINS: list = ["*"]  # Configure for production
    
    # Discount settings
    DEFAULT_DISCOUNT_PERCENTAGE: int = 10
    DISCOUNT_CODE_LENGTH: int = 8

# Global settings instance
settings = Settings()

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./database/hospital_app.db"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Razorpay
    RAZORPAY_KEY_ID: str = "rzp_test_1234567890"
    RAZORPAY_KEY_SECRET: str = "your-razorpay-secret"
    
    # Admin
    ADMIN_COMMISSION_PERCENTAGE: float = 10.0
    
    # CORS
    ALLOWED_ORIGINS: list = ["*"]
    
    class Config:
        env_file = ".env"

settings = Settings()

import os
from typing import Optional

class Settings:
    """Application settings and configuration"""
    
    # API Configuration
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    API_RELOAD: bool = os.getenv("API_RELOAD", "true").lower() == "true"
    
    # CORS Configuration
    CORS_ORIGINS: list = [
        "http://localhost:8080",
        "http://localhost:3000",
        "http://127.0.0.1:8080",
        "http://127.0.0.1:3000"
    ]
    
    # Model Configuration
    MODEL_PATH: str = os.getenv("MODEL_PATH", "./models/fraud_detector.joblib")
    VECTORIZER_PATH: str = os.getenv("VECTORIZER_PATH", "./models/vectorizer.joblib")
    
    # Training Configuration
    DATASET_PATH: str = os.getenv("DATASET_PATH", "./data/training_data.csv")
    MODEL_RETRAIN_THRESHOLD: float = float(os.getenv("MODEL_RETRAIN_THRESHOLD", "0.85"))
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Security Configuration
    API_KEY: Optional[str] = os.getenv("API_KEY")
    
    # Feature flags
    ENABLE_MODEL_TRAINING: bool = os.getenv("ENABLE_MODEL_TRAINING", "true").lower() == "true"
    ENABLE_REAL_TIME_ANALYSIS: bool = os.getenv("ENABLE_REAL_TIME_ANALYSIS", "true").lower() == "true"

settings = Settings()

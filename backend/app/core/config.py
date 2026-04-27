"""
Configuration settings for the AI Content Detector backend.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings and environment variables."""

    # API Configuration
    API_VERSION: str = "v1"
    API_TITLE: str = "AI Content Detector API"
    API_DESCRIPTION: str = "Detect AI-generated content in PDF documents"
    DEBUG: bool = False

    # Model Configuration
    MODEL_NAME: str = "roberta-base-openai-detector"
    MODEL_DEVICE: int = -1  # -1 for CPU, 0+ for GPU device ID

    # Text Processing
    MAX_CHUNK_LENGTH: int = 512  # Max tokens per chunk
    CHUNK_OVERLAP: int = 50  # Overlap between chunks
    MIN_CHUNK_LENGTH: int = 20  # Minimum tokens per chunk

    # Detection Thresholds
    AI_SCORE_THRESHOLD: float = 0.75  # Score above this is "suspicious"
    MIN_CONFIDENCE_SCORE: float = 0.5  # Minimum confidence for prediction

    # API Rate Limiting
    MAX_FILE_SIZE_MB: int = 50  # Maximum PDF file size in MB
    MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024

    # CORS Settings
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]

    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()

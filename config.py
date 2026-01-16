"""
Configuration management for Prospector application.
Uses Pydantic Settings for type-safe configuration with environment variable support.
"""

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or .env file.
    
    Why Pydantic Settings?
    - Type validation at runtime
    - Automatic .env file loading
    - IDE autocomplete support
    - Clear error messages for missing/invalid config
    """
    
    # Application Info
    app_name: str = "Prospector"
    app_version: str = "1.0.0"
    environment: Literal["development", "staging", "production"] = "development"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/prospector.log"
    
    # Data Directories
    input_dir: str = "data/input"
    output_dir: str = "data/output"
    processed_dir: str = "data/processed"
    
    # Web Scraping (Future Phase)
    scraper_delay: int = 2
    scraper_user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    scraper_timeout: int = 30
    max_retries: int = 3
    
    # Rate Limiting
    requests_per_second: int = 1
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    
    @property
    def input_path(self) -> Path:
        """Get input directory as Path object."""
        return Path(self.input_dir)
    
    @property
    def output_path(self) -> Path:
        """Get output directory as Path object."""
        return Path(self.output_dir)
    
    @property
    def processed_path(self) -> Path:
        """Get processed directory as Path object."""
        return Path(self.processed_dir)
    
    def create_directories(self) -> None:
        """Create all required directories if they don't exist."""
        for path in [self.input_path, self.output_path, self.processed_path, Path("logs")]:
            path.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()

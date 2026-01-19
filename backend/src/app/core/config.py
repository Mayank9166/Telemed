"""Core settings and configuration."""
import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    APP_NAME: str = "Telemedicine Appointment Scheduler"
    VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False)
    ENVIRONMENT: str = Field(default="development")
    API_HOST: str = Field(default="0.0.0.0")
    API_PORT: int = Field(default=8000)
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://telemed:telemed_password@localhost:5432/telemed_db"
    )
    
    # JWT
    JWT_SECRET: str = Field(default="your-super-secret-jwt-key-change-in-production")
    JWT_ALGORITHM: str = Field(default="HS256")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production")
    
    # CORS
    FRONTEND_URL: str = Field(default="http://localhost:5173")
    ALLOWED_ORIGINS: str = Field(default="http://localhost:5173,http://localhost:3000")
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse allowed origins into list."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    # Video Provider
    VIDEO_PROVIDER: str = Field(default="twilio")  # 'twilio' or 'agora'
    
    # Twilio
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_API_KEY: Optional[str] = None
    TWILIO_API_SECRET: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None
    
    # Agora
    AGORA_APP_ID: Optional[str] = None
    AGORA_APP_CERTIFICATE: Optional[str] = None
    
    # SMTP Email
    SMTP_HOST: str = Field(default="smtp.gmail.com")
    SMTP_PORT: int = Field(default=587)
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: str = Field(default="noreply@telemed.com")
    SMTP_TLS: bool = Field(default=True)
    
    # Scheduler
    ENABLE_SCHEDULER: bool = Field(default=True)
    REMINDER_24H_ENABLED: bool = Field(default=True)
    REMINDER_2H_ENABLED: bool = Field(default=True)
    
    # Redis (optional)
    REDIS_URL: Optional[str] = None
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FORMAT: str = Field(default="json")  # 'json' or 'text'
    
    # Timezone
    TZ: str = Field(default="UTC")
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=60)
    
    # File Upload
    MAX_UPLOAD_SIZE_MB: int = Field(default=10)
    UPLOAD_FOLDER: str = Field(default="/tmp/uploads")
    
    @validator("VIDEO_PROVIDER")
    def validate_video_provider(cls, v):
        """Validate video provider."""
        if v not in ["twilio", "agora"]:
            raise ValueError("VIDEO_PROVIDER must be 'twilio' or 'agora'")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

from typing import List, Optional, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Smart Building Painting Cost Estimator"
    APP_ENV: str = "development"
    DEBUG: bool = True
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/painting_estimator"
    JWT_SECRET_KEY: str = "super-secret-jwt-key-change-in-production-123456789"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
    ]



    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Union[List[str], str]) -> List[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    # Configurable company details for Quotation PDF Generation
    COMPANY_NAME: str = "Smart Building Painting Solutions Pvt Ltd"
    COMPANY_ADDRESS: str = "123 Painter Avenue, Tech City, Karnataka - 560001"
    COMPANY_PHONE: str = "+91 98765 43210"
    COMPANY_EMAIL: str = "info@smartpainter.com"
    COMPANY_WEBSITE: str = "www.smartpainter.com"
    COMPANY_LOGO_PATH: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

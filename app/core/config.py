from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Core Configuration
    PROJECT_NAME: str = "Mansoori Shop"
    BACKEND_URL: str
    FRONTEND_URL: str

    #Database Configurations
    DATABASE_URL: str

    # JWT SECURITY KEY
    SECRET_JWT_KEY: str

    #Load Environments
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

settings = Settings()
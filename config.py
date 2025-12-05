from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # settings loaded from .env file
    api_secret_key: str
    api_algorithm: str
    api_access_token_expire_minutes: int

    coingecko_api_url: str = "https://api.coingecko.com/api/v3"

    app_name: str = "Cryptocurrency Market API"
    app_version: str = "1.0.0"
    debug: bool = False

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
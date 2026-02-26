from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "MPox Brazil Reporter"
    app_version: str = "0.1.0"
    debug: bool = False
    api_prefix: str = "/api/v1"
    
    # db settings example
    # database_url: Optional[str] = None
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

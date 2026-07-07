from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
  model_config = SettingsConfigDict(
    env_file=".env",
    env_file_encoding="utf-8",
    extra="ignore",
  )
  
  # Application
  app_name: str = "Sonora APP"
  debug: bool = False
  api_v1_prefix: str = "/api/v1"
  
  # Database
  database_url: str
  
  # Security
  secret_key: str
  jwt_algorithm: str = "HS256"
  access_token_expire_minutes: int = 30
  refresh_token_expire_days: int = 7
  
  # Music provider: mock or Spotify
  music_provider: str = "mock"
  spotify_client_id: str | None = None
  spotify_client_secret: str | None = None
  
@lru_cache
def get_settings() -> Settings:
  return Settings()
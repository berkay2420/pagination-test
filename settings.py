from pydantic import Field
from pydantic.v1.env_settings import env_file_sentinel
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    
    database_url: str = Field(default="", env="DATABASE_URL")


settings = Settings()
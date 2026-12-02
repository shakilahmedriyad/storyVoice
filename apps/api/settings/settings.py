from pydantic import BaseSettings
from pydantic_settings import SettingsConfigDict


class Settings(BaseSettings):

    DATABASE_URL: str
    GOOGLE_API_KEY: str

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )


AppConfig = Settings()
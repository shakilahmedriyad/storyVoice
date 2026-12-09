from pydantic_settings import SettingsConfigDict, BaseSettings


class Settings(BaseSettings):

    DATABASE_URL: str
    GOOGLE_API_KEY: str
    BETTER_AUTH_URL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )


AppConfig = Settings()
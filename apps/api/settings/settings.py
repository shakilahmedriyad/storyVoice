"""Application configuration, loaded from the environment / .env file."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Directory containing the API package (apps/api). Resolving paths against this
# instead of the process working directory means `uvicorn main:app` behaves the
# same whether it is started from the repo root or from apps/api.
API_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):

    # --- Local storage -----------------------------------------------------
    # Single root for uploads, audio, images, video and music. The database
    # stores paths relative to this directory.
    DATA_DIR: Path = API_ROOT / "data"

    # --- Database ----------------------------------------------------------
    DATABASE_URL: str = (
        "postgresql+asyncpg://storyvoice:storyvoice@localhost:5432/storyvoice"
    )

    # --- Single-user local mode -------------------------------------------
    # When true, authentication is bypassed entirely: no better-auth server,
    # no cookies, no 401s.
    LOCAL_MODE: bool = True

    # --- Model services ----------------------------------------------------
    # GPU work runs in a separate Python 3.12 process so the API never imports
    # Torch (a Pascal-era GPU and this Python 3.14 venv cannot share an env).
    TTS_SERVICE_URL: str = "http://127.0.0.1:8100"
    COMFYUI_URL: str = "http://127.0.0.1:8188"

    # --- External providers ------------------------------------------------
    GOOGLE_API_KEY: str = ""

    # --- Auth (only used when LOCAL_MODE is false) --------------------------
    # Kept so the better-auth integration stays functional until it is
    # removed; optional so the API boots without it.
    BETTER_AUTH_URL: str = "http://localhost:3000"

    model_config = SettingsConfigDict(
        env_file=API_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


AppConfig = Settings()

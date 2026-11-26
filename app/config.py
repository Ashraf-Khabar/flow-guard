from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Flow Guard Agent"
    db_path: Path = Path("data/app.db")
    exports_dir: Path = Path("data/exports")

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"
    ollama_timeout_seconds: float = 60.0

    # Seuil de confiance minimal en dessous duquel on force la validation humaine
    min_auto_confidence: float = 0.85


settings = Settings()
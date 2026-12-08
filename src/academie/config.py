from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration lue depuis les variables d'environnement (fichier .env en local)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    git_sha: str = "local"
    # Contenu pédagogique (modules Markdown, quiz, scénarios) et données (SQLite, cache).
    content_dir: str = "content"
    data_dir: str = "data"

    # Azure OpenAI (tuteur et atelier)
    azure_openai_endpoint: str = ""
    azure_openai_api_key: str = ""
    azure_openai_chat_deployment: str = "gpt-5.4-mini"
    azure_openai_embedding_deployment: str = "text-embedding-3-small"
    azure_openai_reasoning_effort: str = "low"

    # Garde-fous de coût : appels au modèle par IP (fenêtre glissante) et par jour.
    llm_per_ip: int = 8
    llm_window_s: int = 60
    llm_daily: int = 400

    # Conservation des données d'usage réelles (pseudonymes), en jours.
    retention_days: int = 180


@lru_cache
def get_settings() -> Settings:
    return Settings()

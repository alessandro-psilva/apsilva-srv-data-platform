from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    project_name: str = "apsilva-srv-data-platform"
    project_host: str = "localhost"
    project_port: int = 8000
    app_env: str = "local"
    log_level: str = "info"
    secret_backend: str = "env"
    vault_addr: str = "http://vault:8200"
    vault_token: str = "dev-root-token"
    vault_kv_mount: str = "secret"
    vault_secret_value_key: str = "value"
    databricks_workspace: str = ""
    databricks_token: str = ""
    databricks_token_secret_name: str = "databricks_token"
    cors_allowed_origins: str = "http://localhost:8000,http://127.0.0.1:8000"
    data_ingestion_allowed: str = "ingestion.raw"
    data_ingestion_max_upload_mb: int = 15

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def base_url(self) -> str:
        return f"http://{self.project_host}:{self.project_port}"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


PROJECT_HOST = get_settings().project_host
PROJECT_PORT = get_settings().project_port


def get_base_url() -> str:
    return get_settings().base_url

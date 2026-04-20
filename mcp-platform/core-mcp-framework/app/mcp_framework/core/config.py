from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from ..infrastructure.auth.key_vault import merge_key_vault_secrets


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: Literal["dev", "stage", "prod"] = "dev"
    log_level: str = "INFO"

    mcp_server_name: str = "mcp-server"
    mcp_agent_id: str = "default-agent"

    jwt_secret_key: str = Field(..., alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_audience: str = Field(default="mcp-platform", alias="JWT_AUDIENCE")
    jwt_issuer: str = Field(default="https://issuer.example.com", alias="JWT_ISSUER")
    access_token_expire_minutes: int = Field(default=60, alias="ACCESS_TOKEN_EXPIRE_MINUTES")

    default_cache_ttl_seconds: int = Field(default=300, alias="DEFAULT_CACHE_TTL_SECONDS")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    use_redis_cache: bool = Field(default=False, alias="USE_REDIS_CACHE")

    azure_key_vault_url: str | None = Field(default=None, alias="AZURE_KEY_VAULT_URL")
    otel_exporter_otlp_endpoint: str | None = Field(default=None, alias="OTEL_EXPORTER_OTLP_ENDPOINT")
    otel_service_name: str = Field(default="mcp-platform", alias="OTEL_SERVICE_NAME")
    otel_traces_sampler: float = Field(default=1.0, alias="OTEL_TRACES_SAMPLER")


@lru_cache
def get_settings() -> Settings:
    base_settings = Settings()
    key_vault_values = merge_key_vault_secrets(base_settings.azure_key_vault_url)
    if not key_vault_values:
        return base_settings
    return Settings(**key_vault_values)

import os


os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("JWT_AUDIENCE", "mcp-platform")
os.environ.setdefault("JWT_ISSUER", "https://issuer.example.com")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
os.environ.setdefault("DEFAULT_CACHE_TTL_SECONDS", "60")
os.environ.setdefault("USE_REDIS_CACHE", "false")
os.environ.setdefault("AZURE_KEY_VAULT_URL", "")
os.environ.setdefault("OTEL_EXPORTER_OTLP_ENDPOINT", "")

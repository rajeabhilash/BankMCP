from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient


SUPPORTED_SECRET_NAMES = {
    "jwt-secret-key": "JWT_SECRET_KEY",
    "jwt-algorithm": "JWT_ALGORITHM",
    "jwt-audience": "JWT_AUDIENCE",
    "jwt-issuer": "JWT_ISSUER",
    "otel-exporter-otlp-endpoint": "OTEL_EXPORTER_OTLP_ENDPOINT",
}


def merge_key_vault_secrets(vault_url: str | None) -> dict[str, str]:
    if not vault_url:
        return {}

    credential = DefaultAzureCredential(exclude_interactive_browser_credential=True)
    client = SecretClient(vault_url=vault_url, credential=credential)

    resolved: dict[str, str] = {}
    for secret_name, env_name in SUPPORTED_SECRET_NAMES.items():
        try:
            resolved[env_name] = client.get_secret(secret_name).value
        except Exception:
            continue
    return resolved

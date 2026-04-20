# Container Apps Deployment

- One Azure Container App per MCP server
- Independent revisioning and scaling boundaries
- Managed identity for Key Vault and ACR pull
- Readiness/liveness probes wired to FastAPI health endpoints
- KEDA HTTP scaling enabled through native Container Apps rules

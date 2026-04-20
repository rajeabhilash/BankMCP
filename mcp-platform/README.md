# MCP Platform

Enterprise-grade mono-repo for a modular control plane built with FastAPI, Clean Architecture, JWT/RBAC, pluggable tools, structured observability, cache abstraction, container-first delivery, and Azure-ready deployment assets.

## Structure

```text
/mcp-platform
  /core-mcp-framework
  /self-service-mcp
  /forecast-mcp
  /shared-libs
  /infra
  /devops
  docker-compose.yml
  .env.example
```

## Services

- `self-service-mcp`: card self-service tool server
- `forecast-mcp`: forecast/account tool server

## Local Run

```bash
docker compose up --build
```

## Local Validation

```bash
pip install -r requirements-dev.txt
python run_tests.py
```

## Security

- Bearer JWT with issuer/audience validation
- RBAC enforced at API dependency layer
- Agent-ID driven backend targeting ready for APIM

## Health

- `GET /health/live`
- `GET /health/ready`
- `GET /metrics`

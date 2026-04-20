# APIM Package

- `api.template.xml`: importable API shell
- `policy.xml`: inbound JWT validation, rate limiting, and Agent-ID backend routing
- Intended flow: create APIM service via Bicep, import API artifact, attach policy, then publish revisions per environment

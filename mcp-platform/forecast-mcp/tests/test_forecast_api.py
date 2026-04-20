import os
import unittest

from fastapi.testclient import TestClient
from jose import jwt

os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("JWT_AUDIENCE", "mcp-platform")
os.environ.setdefault("JWT_ISSUER", "https://issuer.example.com")
os.environ.setdefault("USE_REDIS_CACHE", "false")
os.environ.setdefault("AZURE_KEY_VAULT_URL", "")
os.environ.setdefault("OTEL_EXPORTER_OTLP_ENDPOINT", "")

from forecast_mcp.main import app


class ForecastApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    @staticmethod
    def make_token(*, roles: list[str], agent_id: str) -> str:
        return jwt.encode(
            {
                "sub": "tester",
                "roles": roles,
                "aud": "mcp-platform",
                "iss": "https://issuer.example.com",
                "agent_id": agent_id,
            },
            "test-secret",
            algorithm="HS256",
        )

    def test_get_account_success(self):
        token = self.make_token(roles=["account.read"], agent_id="forecast-agent")
        response = self.client.get(
            "/v1/forecast/accounts/acct-001",
            headers={"Authorization": f"Bearer {token}", "X-Agent-ID": "forecast-agent"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["account"]["account_id"], "acct-001")

    def test_get_balance_success(self):
        token = self.make_token(roles=["account.read"], agent_id="forecast-agent")
        response = self.client.get(
            "/v1/forecast/accounts/acct-001/balance",
            headers={"Authorization": f"Bearer {token}", "X-Agent-ID": "forecast-agent"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["balance"]["currency"], "USD")

    def test_tool_execution_and_resources(self):
        token = self.make_token(roles=["account.read"], agent_id="forecast-agent")
        tool_response = self.client.post(
            "/v1/tools/get_account_details/execute",
            headers={"Authorization": f"Bearer {token}", "X-Agent-ID": "forecast-agent"},
            json={"input": {"account_id": "acct-001"}},
        )
        resource_response = self.client.get(
            "/v1/resources/forecast_accounts_catalog",
            headers={"Authorization": f"Bearer {token}", "X-Agent-ID": "forecast-agent"},
        )
        self.assertEqual(tool_response.status_code, 200)
        self.assertEqual(tool_response.json()["result"]["account_id"], "acct-001")
        self.assertEqual(resource_response.status_code, 200)
        self.assertEqual(len(resource_response.json()["result"]["accounts"]), 2)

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

from self_service_mcp.main import app


class SelfServiceApiTests(unittest.TestCase):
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

    def test_list_cards_success(self):
        token = self.make_token(roles=["card.read"], agent_id="self-service-agent")
        response = self.client.get(
            "/v1/self-service/cards/user-123",
            headers={"Authorization": f"Bearer {token}", "X-Agent-ID": "self-service-agent"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["cards"]), 2)

    def test_activate_card_success(self):
        token = self.make_token(roles=["card.write"], agent_id="self-service-agent")
        response = self.client.put(
            "/v1/self-service/cards/activate",
            headers={"Authorization": f"Bearer {token}", "X-Agent-ID": "self-service-agent"},
            json={"user_id": "user-123", "card_id": "card-002"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "active")

    def test_prompt_and_resource_catalog_available(self):
        token = self.make_token(roles=["card.read"], agent_id="self-service-agent")
        prompts_response = self.client.get(
            "/v1/prompts",
            headers={"Authorization": f"Bearer {token}", "X-Agent-ID": "self-service-agent"},
        )
        resources_response = self.client.get(
            "/v1/resources/user_cards_catalog",
            headers={"Authorization": f"Bearer {token}", "X-Agent-ID": "self-service-agent"},
        )
        self.assertEqual(prompts_response.status_code, 200)
        self.assertTrue(any(item["name"] == "self_service_resolution_prompt" for item in prompts_response.json()))
        self.assertEqual(resources_response.status_code, 200)
        self.assertIn("cards", resources_response.json()["result"])

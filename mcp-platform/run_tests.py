from __future__ import annotations

import importlib.util
import os
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "core-mcp-framework" / "app"))
sys.path.insert(0, str(ROOT / "self-service-mcp" / "app"))
sys.path.insert(0, str(ROOT / "forecast-mcp" / "app"))

os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("JWT_AUDIENCE", "mcp-platform")
os.environ.setdefault("JWT_ISSUER", "https://issuer.example.com")
os.environ.setdefault("USE_REDIS_CACHE", "false")
os.environ.setdefault("AZURE_KEY_VAULT_URL", "")
os.environ.setdefault("OTEL_EXPORTER_OTLP_ENDPOINT", "")

TEST_FILES = [
    ROOT / "core-mcp-framework" / "tests" / "test_cache.py",
    ROOT / "self-service-mcp" / "tests" / "test_self_service_api.py",
    ROOT / "forecast-mcp" / "tests" / "test_forecast_api.py",
]


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load test module: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    suite = unittest.TestSuite()
    loader = unittest.defaultTestLoader

    for test_file in TEST_FILES:
        module = load_module(test_file)
        suite.addTests(loader.loadTestsFromModule(module))

    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())

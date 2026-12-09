import pytest
from fastapi.testclient import TestClient as _TestClient

from weboql.main import app


@pytest.fixture(scope="module")
def client():
    """Build the test client per module instead of at import time.

    Importing ``TestClient`` under its own name also makes pytest stop
    treating the imported class as a collectable test class.
    """
    return _TestClient(app)


def test_schema_endpoint_returns_shared_catalog(client):
    response = client.get("/api/v1/schema")

    assert response.status_code == 200
    payload = response.json()

    assert payload["source"] == "oqlos"
    assert {dialect["id"] for dialect in payload["dialects"]} >= {"cql", "oql"}
    assert "pompa" in payload["objectFunctionMap"]
    assert payload["paramUnitMap"]["ciśnienie"]["units"] == ["mbar", "bar"]


def test_dsl_page_is_served(client):
    response = client.get("/dsl")

    assert response.status_code == 200
    assert "DSL Client for CQL and OQL" in response.text

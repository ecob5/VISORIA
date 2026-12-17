import pytest
from fastapi.testclient import TestClient

from app.main import app, engine
from demo import run, scenarios


@pytest.mark.parametrize("case", list(scenarios()))
def test_flow(case, monkeypatch):
    with engine.connect() as connection, TestClient(app) as client:
        transaction = connection.begin()
        from contextlib import nullcontext

        monkeypatch.setattr(engine, "begin", lambda: nullcontext(connection))
        approved, rejected = run(client, case)
        report = approved["report"]
        assert report["decision"] == "APPROVED"
        assert rejected["report"]["decision"] == "REJECTED"
        assert rejected["report"]["divergences"]
        url = f"/products/{report['product_id']}/recipes"
        recipe = case["recipe"]
        assert (
            client.post(
                url, json={**recipe, "total": {"minimum": 90, "maximum": 99}}
            ).status_code
            == 422
        )
        assert client.post(url, json=recipe).json()["version"] == 2
        monkeypatch.setattr(engine, "connect", lambda: nullcontext(connection))
        assert client.get(f"/inspections/{approved['id']}").json() == approved
        assert client.get(f"/recipes/{approved['recipe_id']}").json()["version"] == 1
        transaction.rollback()

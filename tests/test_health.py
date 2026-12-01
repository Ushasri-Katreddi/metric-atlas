import asyncio

import httpx

from portfolio_iq.main import create_app


def test_health_returns_stable_versioned_contract(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("PIQ_LOG_LEVEL", raising=False)
    transport = httpx.ASGITransport(app=create_app())

    async def check_routes():
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test"
        ) as client:
            response = await client.get("/api/v1/health")

            assert response.status_code == 200
            assert response.headers["content-type"] == "application/json"
            assert response.json() == {"status": "ok"}
            assert (await client.get("/health")).status_code == 404

    asyncio.run(check_routes())

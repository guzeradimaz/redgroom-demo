from redgroom_bot.api import create_app


async def test_api(cfg, repo, aiohttp_client=None):
    from aiohttp.test_utils import TestClient, TestServer
    async with TestClient(TestServer(create_app(cfg, repo))) as c:
        r = await (await c.get("/api/prices?breed=spitz")).json()
        assert r["size"] == "s" and r["services"][0] == {"id": "complex", "name": "Комплекс", "from": 50, "minutes": 120}
        r = await (await c.get("/api/slots?breed=spitz&service=complex&date=2026-12-05")).json()
        assert r["slots"][0] == "10:00"
        assert (await c.get("/api/slots?service=nope")).status == 400

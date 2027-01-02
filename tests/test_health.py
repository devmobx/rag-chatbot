async def test_health_returns_200(client):
    async with client as c:
        response = await c.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}

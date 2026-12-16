from pathlib import Path

from tests.conftest import ClientFactory


async def test_health_ok(client_for: ClientFactory, isolated_db_url: str) -> None:
    async with client_for(isolated_db_url) as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


async def test_ready_ok(client_for: ClientFactory, isolated_db_url: str) -> None:
    async with client_for(isolated_db_url) as client:
        resp = await client.get("/ready")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ready"}


async def test_ready_unavailable_hides_details(client_for: ClientFactory, tmp_path: Path) -> None:
    # Controlled failure: SQLite cannot open a directory as a database file.
    bad_path = tmp_path.as_posix()
    async with client_for(f"sqlite+aiosqlite:///{bad_path}") as client:
        resp = await client.get("/ready")
    assert resp.status_code == 503
    assert resp.json() == {"status": "unavailable"}
    assert bad_path not in resp.text
    assert "sqlite" not in resp.text.lower()

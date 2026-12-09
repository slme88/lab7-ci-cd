"""Регрессионные тесты API user_backend (адаптация тестов лабораторной работы №4)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from user_backend.app import app, get_pool

USERS = [
    {"id": 1, "email": "ivanov@mtuci.ru", "full_name": "Иванов Иван"},
    {"id": 2, "email": "petrova@mtuci.ru", "full_name": "Петрова Анна"},
    {"id": 3, "email": "sidorov@mtuci.ru", "full_name": "Сидоров Пётр"},
]


class FakeConnection:
    """Заглушка соединения asyncpg."""

    def __init__(self, *, fail: bool = False, rows: list[dict] | None = None) -> None:
        self.fail = fail
        self.rows = rows if rows is not None else list(USERS)

    async def fetchval(self, _query: str):
        if self.fail:
            raise RuntimeError("database is unavailable")
        return 1

    async def fetch(self, _query: str) -> list[dict]:
        if self.fail:
            raise RuntimeError("database is unavailable")
        return list(self.rows)

    async def execute(self, _query: str) -> None:
        return None


class FakeAcquire:
    def __init__(self, connection: FakeConnection) -> None:
        self.connection = connection

    async def __aenter__(self) -> FakeConnection:
        return self.connection

    async def __aexit__(self, *_exc) -> bool:
        return False


class FakePool:
    def __init__(self, connection: FakeConnection) -> None:
        self.connection = connection

    def acquire(self) -> FakeAcquire:
        return FakeAcquire(self.connection)


def make_client(fail: bool = False, rows: list[dict] | None = None) -> TestClient:
    """Клиент с подменённым пулом соединений (без реальной БД)."""
    app.dependency_overrides[get_pool] = lambda: FakePool(
        FakeConnection(fail=fail, rows=rows)
    )
    client = TestClient(app)
    client.dependency_overrides = app.dependency_overrides
    return client


@pytest.fixture
def client() -> Iterator[TestClient]:
    yield make_client()
    app.dependency_overrides.clear()


def test_root_returns_service_info() -> None:
    """GET / возвращает информацию о сервисе и не обращается к БД."""
    response = make_client(fail=True).get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "my-app"


def test_health_returns_ok() -> None:
    """GET /api/v1/health возвращает 200 и статус ok."""
    response = make_client().get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_returns_503_when_database_is_down() -> None:
    """GET /api/v1/health возвращает 503, если БД недоступна."""
    response = make_client(fail=True).get("/api/v1/health")
    assert response.status_code == 503
    assert "database is unavailable" in response.json()["detail"]


def test_get_users_returns_seeded_users(client: TestClient) -> None:
    """GET /api/v1/users возвращает всех пользователей."""
    response = client.get("/api/v1/users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0] == USERS[0]


def test_get_users_empty_database() -> None:
    """GET /api/v1/users возвращает пустой список для пустой БД."""
    response = make_client(rows=[]).get("/api/v1/users")
    assert response.status_code == 200
    assert response.json() == []


def test_get_users_response_schema() -> None:
    """Каждый пользователь содержит id, email и full_name."""
    data = make_client().get("/api/v1/users").json()
    for user in data:
        assert set(user) == {"id", "email", "full_name"}
        assert user["email"].endswith("@mtuci.ru")


def test_unknown_route_returns_404(client: TestClient) -> None:
    """Неизвестный маршрут возвращает 404."""
    response = client.get("/api/v1/unknown")
    assert response.status_code == 404

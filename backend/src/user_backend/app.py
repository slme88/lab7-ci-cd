"""HTTP-приложение со списком пользователей (сервис backend проекта лаб. №6)."""

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, AsyncIterator

from fastapi import Depends, FastAPI, HTTPException, Request

from .settings import settings

if TYPE_CHECKING:  # pragma: no cover
    import asyncpg

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL
);
"""

SEED_USERS = """
INSERT INTO users (email, full_name)
VALUES
    ('ivanov@mtuci.ru', 'Иванов Иван'),
    ('petrova@mtuci.ru', 'Петрова Анна'),
    ('sidorov@mtuci.ru', 'Сидоров Пётр')
ON CONFLICT (email) DO NOTHING;
"""


async def get_pool(request: Request):
    """Возвращает пул соединений с БД (подменяется в тестах)."""
    import asyncpg  # импорт внутри функции, чтобы тесты не требовали драйвер

    pool = getattr(request.app.state, "pool", None)
    if not isinstance(pool, asyncpg.Pool):
        raise HTTPException(status_code=503, detail="database is unavailable")
    return pool


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Создаёт пул соединений и готовит таблицу при старте.

    Если база недоступна, сервис всё равно стартует: контейнер можно запустить
    без PostgreSQL, а маршрут ``/api/v1/health`` вернёт 503.
    """
    import asyncpg

    app.state.pool = None
    try:
        pool = await asyncpg.create_pool(settings.database_dsn, min_size=1, max_size=5)
        async with pool.acquire() as conn:
            await conn.execute(CREATE_TABLE)
            await conn.execute(SEED_USERS)
        app.state.pool = pool
    except Exception:
        app.state.pool = None
    yield
    if app.state.pool is not None:
        await app.state.pool.close()


app = FastAPI(title="Users API", version="0.1.0", lifespan=lifespan)


@app.get("/")
async def root() -> dict[str, str]:
    """Корневой маршрут: информация о сервисе (не требует БД)."""
    return {"service": "my-app-broken", "version": app.version, "docs": "/docs"}


@app.get("/api/v1/health")
async def health(pool=Depends(get_pool)) -> dict[str, str]:
    """Проверка доступности сервиса и базы данных."""
    try:
        async with pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
    except Exception as exc:  # pragma: no cover - защита от падения healthcheck
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"status": "degraded"}


@app.get("/api/v1/users")
async def list_users(pool=Depends(get_pool)) -> list[dict[str, object]]:
    """Возвращает список пользователей из базы данных."""
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT id, email, full_name FROM users ORDER BY id")
    return [dict(row) for row in rows]

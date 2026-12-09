# lab7-ci-cd — автоматизация сборки и тестирования

Проект сервиса `backend` из лабораторной работы №6, подготовленный для
лабораторной работы №7 (CI/CD на GitHub Actions).

## Структура

```
backend/src/user_backend/   FastAPI-приложение (Users API)
tests/test_user.py          регрессионные тесты (адаптированы из лаб. №4)
.github/workflows/          regression.yml, tests.yml, build-and-delivery.yml
Dockerfile                  образ API для Docker Hub
docker-compose.yml          локальный запуск API + PostgreSQL
```

## Локальные проверки

```bash
pip install -r requirements.txt
python -m pytest tests/ -v
docker compose up --build
curl http://localhost:8002/api/v1/users
```

## Пайплайны

- **Regression test** — запускается при открытии PR в `main`, выполняет
  `tests/test_user.py`. Является обязательной проверкой для слияния.
- **Full tests** — запускается при каждом пуше в `main`, выполняет все тесты.
- **Build and Delivery** — запускается после успешного `Full tests` и публикует
  образ `slme88/my-app:latest` на Docker Hub.

Для работы доставки в настройках репозитория заданы переменная
`DOCKERHUB_USERNAME` и секрет `DOCKERHUB_TOKEN`.

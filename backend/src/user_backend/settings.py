"""Настройки приложения из переменных окружения / файла .env."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Конфигурация сервиса."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_user: str = "lab6_user"
    postgres_password: str = "lab6_pass"
    postgres_db: str = "lab6_db"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    api_port: int = 8000

    @property
    def database_dsn(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()

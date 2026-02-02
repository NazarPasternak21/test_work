from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="src/.env", extra="ignore")

    app_name: str = "ShipEngine Addresses Demo"
    app_description: str = "Async FastAPI + SQLAlchemy + Postgres + ARQ demo"
    app_version: str = "0.1.0"
    environment: str = "local"

    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_server: str = "db"
    postgres_port: int = 5432
    postgres_db: str = "addresses_db"

    redis_queue_host: str = "redis"
    redis_queue_port: int = 6379
    redis_queue_db: int = 0

    @property
    def database_url_async(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_server}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def database_url_sync(self) -> str:
        # Alembic needs sync driver
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_server}:{self.postgres_port}/{self.postgres_db}"
        )


    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        # Backwards/compat alias for code that expects this name
        return self.database_url_async

    @property
    def SQLALCHEMY_DATABASE_URI_SYNC(self) -> str:
        return self.database_url_sync


settings = Settings()

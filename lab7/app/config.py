from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Users, Transactions & Query Optimization API (Lab 7)"
    app_version: str = "1.5.0"
    database_url: str = "sqlite:///./data/users.db"
    log_level: str = "INFO"
    jwt_secret_key: str = "lab7-secret-key-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    slow_query_threshold_ms: float = 5.0


settings = Settings()
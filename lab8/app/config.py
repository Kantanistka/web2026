from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Secure API behind Nginx (Lab 8)"
    app_version: str = "1.6.0"
    database_url: str = "sqlite:///./data/users.db"
    log_level: str = "INFO"
    jwt_secret_key: str = "lab8-secret-key-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    cors_origins: str = "http://localhost:8088,https://localhost:8448"


settings = Settings()
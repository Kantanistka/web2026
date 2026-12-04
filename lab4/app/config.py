from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Users Layered API (Lab 4)"
    app_version: str = "1.2.0"
    database_url: str = "sqlite:///./data/users.db"
    log_level: str = "INFO"


settings = Settings()
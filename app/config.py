from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./incident_alerting.db"
    worker_poll_interval_seconds: float = 1.0
    max_delivery_attempts: int = 5


settings = Settings()

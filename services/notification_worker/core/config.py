from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    REDIS_URL: str = "redis://localhost:6379/0"
    CONSUMER_NAME: str = "notification_worker_1"
    STREAM_NAME: str = "tasks:due"
    GROUP_NAME: str = "notification_workers"
    MAIN_PANEL_URL: str = "http://127.0.0.1:8000"
    INTERNAL_API_SECRET: str
    NOTIFIERS: str = "console,telegram"  # через запятую: console,telegram
    BOT_TOKEN: str = ""
    TELEGRAM_PROXY: str = ""

settings = Settings()

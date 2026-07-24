from pydantic_settings import BaseSettings, SettingsConfigDict
from uuid import UUID

class SettingsTimeTaskWorker(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    APP_NAME: str = "time_task_worker"
    REDIS_URL: str = "redis://localhost:6379/0"
    POLL_INTERVAL_SEC: int = 60
    NEXTCLOUD_URL: str
    NEXTCLOUD_USER: str
    NEXTCLOUD_APP_PASSWORD: str
    DEFAULT_UNIC_ID: UUID  # кому слать, пока один маппинг
    THRESHOLD_1D_HOURS: int = 24
    THRESHOLD_2H_HOURS: int = 2
    THRESHOLD_TOLERANCE_MINUTES: int = 10  # допуск окна под poll


settings = SettingsTimeTaskWorker()
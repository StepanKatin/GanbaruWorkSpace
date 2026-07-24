from pydantic_settings import BaseSettings, SettingsConfigDict

class SettingsMainPanel(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "main_panel"
    DEBUG: bool = False

    DATABASE_URL: str

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 360
    COOKIE_NAME: str = "access_token"
    COOKIE_SECURE: bool = False      # True за HTTPS в проде
    COOKIE_SAMESITE: str = "lax"
    # redis
    REDIS_URL: str = "redis://localhost:6379/0"
    # внутренний доступ для воркеров
    INTERNAL_API_SECRET: str = "forrealybigboys676767secretkey"
    TELEGRAM_BOT_USERNAME: str = ""
    # Dev CORS (prod: same-origin via Nginx — можно оставить пустым)
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

settings = SettingsMainPanel()
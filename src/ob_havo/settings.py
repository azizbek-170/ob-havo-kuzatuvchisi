from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """.env fayldan o'qiladigan sozlamalar."""
    base_url: str          # soxta serverning manzili
    token: str             # maxfiy kalit
    bot_token: str = ""    # Telegram bot token (bo'sh bo'lsa bot ishlamaydi)
    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
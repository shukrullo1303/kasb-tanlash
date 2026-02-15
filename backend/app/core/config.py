# app/core/config.py ichida
from pydantic_settings import BaseSettings, SettingsConfigDict
import os

# Hozirgi fayl joylashgan joydan 2 qadam yuqoriga (backend/ papkasiga) chiqish
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_path = os.path.join(base_dir, ".env")

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_ALG: str = "HS256"
    ACCESS_TOKEN_MIN: int
    FIELD_KEY: str

    model_config = SettingsConfigDict(env_file=env_path)

settings = Settings()
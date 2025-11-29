import os
from enum import Enum

import redis
from pydantic.v1 import BaseSettings


class Settings(BaseSettings):
    debug: bool = False

    database_url: str = 'postgresql+psycopg://admin:admin@postgres_m2k:5432/m2k'
    redis_conn: str = redis.from_url("redis://127.0.0.1:6379")
    allowed_origins: list[str] = [
        "http://localhost:5137",  # frontend
    ]

    class Config:
        env_file = ".env"


settings = Settings()

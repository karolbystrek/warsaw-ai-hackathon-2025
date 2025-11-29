import os
from enum import Enum

from pydantic.v1 import BaseSettings


class Settings(BaseSettings):
    debug: bool = False
    database_url: str = 'sqlite+aiosqlite:///test.db'

    class Config:
        env_file = ".env"


settings = Settings()

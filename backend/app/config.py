import os
from enum import Enum

import redis
from pydantic.v1 import BaseSettings


class Settings(BaseSettings):
    debug: bool = False

    database_url: str = 'postgresql+psycopg://admin:admin@postgres_m2k:5432/m2k'
    redis_url: str = "redis://redis:6379"

    allowed_origins: list[str] = [
        "http://localhost:5173",  # frontend
    ]
    
    # RAG Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    cyfronet_api_key: str = os.getenv("CYFRONET_API_KEY", "")
    pinecone_api_key: str = os.getenv("PINECONE_API_KEY", "")
    pinecone_index_name: str = os.getenv("PINECONE_INDEX_NAME", "hackaton-rag")
    processed_metadata_folder: str = os.getenv("PROCESSED_METADATA_FOLDER", "../processed_metadata")

    class Config:
        env_file = ".env"


settings = Settings()

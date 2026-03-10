import os
from pathlib import Path
from typing import ClassVar
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_ROOT: ClassVar[Path] = Path(__file__).parent.parent
    DATA_DIR: ClassVar[Path] = Path(__file__).parent.parent / "data"
    DOCUMENTS_DIR: ClassVar[Path] = Path(__file__).parent.parent / "data" / "documents"
    VECTOR_DB_DIR: ClassVar[Path] = Path(__file__).parent.parent / "vector_db"

    CHROMA_COLLECTION_NAME: str = "ai_documents"
    CHROMA_PERSIST_DIR: str = str(Path(__file__).parent.parent / "vector_db")

    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434") or "http://localhost:11434"
    LLM_MODEL: str = os.getenv("LLM_MODEL", "phi3:mini") or "phi3:mini"
    LLM_TEMPERATURE: float = 0.3
    LLM_TIMEOUT: int = 120

    EMBEDDING_MODEL: str = "nomic-embed-text"
    EMBEDDING_TIMEOUT: int = 30

    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100
    TOP_K_RETRIEVAL: int = 3

    API_HOST: str = os.getenv("API_HOST", "0.0.0.0") or "0.0.0.0"
    API_PORT: int = int(os.getenv("API_PORT", "8000") or "8000")

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO") or "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
Settings.DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
Settings.VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

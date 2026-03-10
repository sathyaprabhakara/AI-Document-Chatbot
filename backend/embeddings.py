import logging
from typing import List
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from backend.config import settings

logger = logging.getLogger(__name__)


class OllamaEmbeddings:

    def __init__(self, model_name: str = settings.EMBEDDING_MODEL, base_url: str = settings.OLLAMA_BASE_URL):
        self.model_name = model_name
        self.base_url = base_url
        self.endpoint = f"{base_url}/api/embed"
        self.session = self._create_session()
        logger.info(f"Initialized OllamaEmbeddings with {model_name}")

    @staticmethod
    def _create_session() -> requests.Session:
        session = requests.Session()
        retry_strategy = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def _embed(self, text: str) -> List[float]:
        try:
            response = self.session.post(
                self.endpoint,
                json={"model": self.model_name, "input": text},
                timeout=settings.EMBEDDING_TIMEOUT
            )
            response.raise_for_status()
            return response.json()["embeddings"][0]
        except requests.exceptions.RequestException as e:
            logger.error(f"Embedding API error: {e}")
            raise
        except (KeyError, IndexError) as e:
            logger.error(f"Invalid embedding response: {e}")
            raise

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        embeddings = []
        for text in texts:
            try:
                embedding = self._embed(text)
                embeddings.append(embedding)
            except Exception as e:
                logger.error(f"Failed to embed text: {e}")
                raise
        logger.info(f"Generated {len(embeddings)} embeddings")
        return embeddings

    def embed_query(self, text: str) -> List[float]:
        return self._embed(text)


_embeddings_instance = None


def get_embeddings() -> OllamaEmbeddings:
    global _embeddings_instance
    if _embeddings_instance is None:
        _embeddings_instance = OllamaEmbeddings()
    return _embeddings_instance

import logging
from typing import List, Tuple
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import chromadb

from backend.config import settings
from backend.embeddings import get_embeddings

logger = logging.getLogger(__name__)


class RAGPipeline:

    SYSTEM_PROMPT = """You are a knowledgeable assistant helping users understand provided documents.

Instructions:
- Answer questions based ONLY on the provided context
- Be concise and accurate
- If information is not in the document, say "This information is not available in the provided documents"
- Cite specific sections when relevant
- Structure complex answers clearly"""

    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        self.collection = self.client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )
        self.embeddings = get_embeddings()
        self.session = self._create_session()
        logger.info(f"Initialized RAG Pipeline with {settings.LLM_MODEL}")

    @staticmethod
    def _create_session() -> requests.Session:
        session = requests.Session()
        retry_strategy = Retry(total=2, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def retrieve_documents(self, query: str, top_k: int = settings.TOP_K_RETRIEVAL) -> List[Tuple[str, float]]:
        try:
            query_embedding = self.embeddings.embed_query(query)
            results = self.collection.query(query_embeddings=[query_embedding], n_results=top_k)
            
            if not results["documents"] or not results["documents"][0]:
                raise ValueError("No relevant documents found")
            
            docs = [(doc, 1 - dist) for doc, dist in zip(results["documents"][0], results["distances"][0])]
            logger.info(f"Retrieved {len(docs)} documents for query")
            return docs
        except requests.exceptions.RequestException as e:
            logger.error(f"Retrieval error: {e}")
            raise
        except Exception as e:
            logger.error(f"Document retrieval failed: {e}")
            raise

    def format_context(self, documents: List[Tuple[str, float]]) -> str:
        parts = []
        for i, (doc, score) in enumerate(documents, 1):
            parts.append(f"[Relevance: {score:.0%}]\n{doc}")
        return "\n---\n".join(parts)

    def query_llm(self, query: str, context: str) -> str:
        prompt = f"""{self.SYSTEM_PROMPT}

Context:
{context}

Question: {query}

Answer:"""

        try:
            response = self.session.post(
                f"{settings.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": settings.LLM_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": settings.LLM_TEMPERATURE
                },
                timeout=settings.LLM_TIMEOUT
            )
            response.raise_for_status()
            return response.json()["response"].strip()
        except requests.exceptions.RequestException as e:
            logger.error(f"LLM request failed: {e}")
            raise
        except (KeyError, ValueError) as e:
            logger.error(f"Invalid LLM response: {e}")
            raise

    def process_query(self, query: str) -> dict:
        try:
            docs = self.retrieve_documents(query)
            context = self.format_context(docs)
            answer = self.query_llm(query, context)
            
            logger.info(f"Query processed successfully")
            return {
                "success": True,
                "query": query,
                "answer": answer,
                "retrieved_documents": len(docs)
            }
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return {
                "success": False,
                "query": query,
                "error": str(e),
                "answer": None
            }


_rag_instance = None


def get_rag_pipeline() -> RAGPipeline:
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = RAGPipeline()
    return _rag_instance

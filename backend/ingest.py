import logging
from pathlib import Path
from typing import List
import uuid

from pypdf import PdfReader
import chromadb

from backend.config import settings
from backend.embeddings import get_embeddings

logger = logging.getLogger(__name__)


class DocumentIngestionPipeline:

    def __init__(self):
        self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        self.collection = self.client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )
        self.embeddings = get_embeddings()
        logger.info(f"Initialized pipeline - Collection: {settings.CHROMA_COLLECTION_NAME}")

    def load_pdf(self, pdf_path: str) -> str:
        pdf_path_obj = Path(pdf_path)
        if not pdf_path_obj.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        try:
            reader = PdfReader(pdf_path_obj)
            text = "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
            logger.info(f"Extracted {len(reader.pages)} pages from {pdf_path_obj.name}")
            return text
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            raise

    @staticmethod
    def split_text(text: str, chunk_size: int = settings.CHUNK_SIZE, overlap: int = settings.CHUNK_OVERLAP) -> List[str]:
        if len(text) <= chunk_size:
            return [text] if text.strip() else []
        
        chunks = []
        start = 0
        step = chunk_size - overlap
        
        while start < len(text):
            chunk = text[start:start + chunk_size]
            if chunk.strip():
                chunks.append(chunk)
            start += step
        
        return chunks

    def ingest_pdf(self, pdf_path: str, document_name: str = None) -> dict:
        if not document_name:
            document_name = Path(pdf_path).stem

        try:
            text = self.load_pdf(pdf_path)
            chunks = self.split_text(text)
            
            if not chunks:
                raise ValueError("No content extracted from PDF")
            
            embeddings = self.embeddings.embed_documents(chunks)
            
            ids = [f"{document_name}_{uuid.uuid4().hex[:8]}_{i}" for i in range(len(chunks))]
            metadatas = [
                {"document_name": document_name, "chunk_index": i, "chunk_size": len(chunk)}
                for i, chunk in enumerate(chunks)
            ]
            
            self.collection.add(ids=ids, embeddings=embeddings, documents=chunks, metadatas=metadatas)
            
            logger.info(f"Ingested {document_name}: {len(chunks)} chunks, {len(text)} chars")
            return {
                "success": True,
                "document_name": document_name,
                "chunks_created": len(chunks),
                "embeddings_generated": len(embeddings),
                "total_text_length": len(text)
            }
        except Exception as e:
            logger.error(f"Ingestion error: {e}")
            raise

    def list_documents(self) -> List[str]:
        try:
            all_items = self.collection.get()
            names = set()
            if all_items["metadatas"]:
                names = {m.get("document_name") for m in all_items["metadatas"] if "document_name" in m}
            logger.info(f"Listed {len(names)} documents")
            return list(names)
        except Exception as e:
            logger.error(f"List error: {e}")
            raise

    def clear_database(self):
        try:
            for pdf_file in settings.DOCUMENTS_DIR.glob("*.pdf"):
                pdf_file.unlink()
                logger.info(f"Deleted: {pdf_file.name}")
            
            self.client.delete_collection(name=settings.CHROMA_COLLECTION_NAME)
            self.collection = self.client.get_or_create_collection(
                name=settings.CHROMA_COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}
            )
            logger.info("Database cleared")
        except Exception as e:
            logger.error(f"Clear error: {e}")
            raise


_pipeline_instance = None


def get_ingestion_pipeline() -> DocumentIngestionPipeline:
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = DocumentIngestionPipeline()
    return _pipeline_instance

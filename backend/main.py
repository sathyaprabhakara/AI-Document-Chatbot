import logging
from typing import List, Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.config import settings
from backend.ingest import get_ingestion_pipeline
from backend.rag_pipeline import get_rag_pipeline

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Document Chatbot API",
    description="RAG-powered document Q&A system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info("Initializing backend services")
ingestion_pipeline = get_ingestion_pipeline()
rag_pipeline = get_rag_pipeline()


class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    success: bool
    query: str
    answer: Optional[str] = None
    error: Optional[str] = None


class UploadResponse(BaseModel):
    success: bool
    document_name: Optional[str] = None
    chunks_created: Optional[int] = None
    error: Optional[str] = None


class DocumentListResponse(BaseModel):
    documents: List[str]
    count: int


class HealthResponse(BaseModel):
    status: str
    message: str


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "message": "AI Document Chatbot backend is running"
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    try:
        if not file.filename.lower().endswith('.pdf'):
            logger.warning(f"Invalid file type: {file.filename}")
            raise HTTPException(status_code=400, detail="Only PDF files are supported")

        file_path = settings.DOCUMENTS_DIR / file.filename
        contents = await file.read()
        
        with open(file_path, 'wb') as f:
            f.write(contents)

        result = ingestion_pipeline.ingest_pdf(str(file_path), document_name=file.filename)

        return {
            "success": True,
            "document_name": result["document_name"],
            "chunks_created": result["chunks_created"],
            "error": None
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    try:
        if not request.query or not request.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        result = rag_pipeline.process_query(request.query)

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Query processing failed"))

        return {
            "success": True,
            "query": request.query,
            "answer": result["answer"],
            "error": None
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query error: {e}")
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@app.get("/documents", response_model=DocumentListResponse)
async def list_documents():
    try:
        documents = ingestion_pipeline.list_documents()
        return {
            "documents": documents,
            "count": len(documents)
        }
    except Exception as e:
        logger.error(f"List error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")


@app.delete("/documents")
async def clear_documents():
    try:
        ingestion_pipeline.clear_database()
        return {
            "success": True,
            "message": "All documents cleared from database"
        }
    except Exception as e:
        logger.error(f"Clear error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to clear documents: {str(e)}")


@app.on_event("startup")
async def startup_event():
    logger.info("=" * 60)
    logger.info("AI Document Chatbot Backend Starting")
    logger.info("=" * 60)
    logger.info(f"LLM Model: {settings.LLM_MODEL}")
    logger.info(f"Ollama URL: {settings.OLLAMA_BASE_URL}")
    logger.info(f"Vector DB: {settings.CHROMA_PERSIST_DIR}")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Backend Shutting Down")
    
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD
    )

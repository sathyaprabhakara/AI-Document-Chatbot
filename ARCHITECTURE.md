# System Architecture & Data Flow

## High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    FRONTEND (Streamlit)                          │
│                   http://localhost:8501                          │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  • Document upload interface                            │   │
│  │  • Chat interface                                       │   │
│  │  • Document management                                  │   │
│  └─────────────────────────────────────────────────────────┘   │
└────────────────┬─────────────────────────────────────────────────┘
                 │
                 │ HTTP Requests (JSON)
                 │
┌────────────────▼─────────────────────────────────────────────────┐
│                  BACKEND (FastAPI)                                │
│                 http://localhost:8000                             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  API Endpoints:                                         │   │
│  │  • POST   /upload    - Upload PDF files                │   │
│  │  • POST   /query     - Query documents                 │   │
│  │  • GET    /documents - List uploaded documents         │   │
│  │  • DELETE /documents - Clear database                  │   │
│  │  • GET    /health    - Health check                    │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────┬──────────────────────────────┬──────────────────┬──────┘
          │                              │                  │
          ▼                              ▼                  ▼
    ┌──────────────┐            ┌──────────────┐    ┌──────────────┐
    │   Ingest     │            │ RAG Pipeline │    │ Embeddings   │
    │  Pipeline    │            │              │    │   Module     │
    └──────────────┘            └──────────────┘    └──────────────┘
          │                              │                  │
          ▼                              ▼                  ▼
    ┌──────────────────────────────────────────────────────────┐
    │           OLLAMA (Local LLM Runtime)                     │
    │          http://localhost:11434                          │
    │  ┌──────────────────────────────────────────────────┐  │
    │  │  • llama3 model (LLM generation)                 │  │
    │  │  • nomic-embed-text (embeddings)                 │  │
    │  └──────────────────────────────────────────────────┘  │
    └──────────────────────────────────────────────────────────┘
          │                              │                  │
          ▼                              ▼                  ▼
    ┌──────────────┐            ┌──────────────┐    ┌──────────────┐
    │ PDFs on Disk │            │ ChromaDB     │    │ ChromaDB     │
    │              │            │ Collections  │    │ Collections  │
    │ data/        │            │              │    │              │
    │ documents/   │            └──────────────┘    └──────────────┘
    └──────────────┘
```

---

## Data Flow for Document Upload

```
User uploads PDF
        │
        ▼
┌──────────────────┐
│  Validate File   │
│  (PDF format)    │
└────────┬─────────┘
         │
         ▼
┌──────────────────────────┐
│  Save PDF to Disk        │
│  data/documents/         │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Extract Text with PyPDF │
│  (all pages combined)    │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Split into Chunks       │
│  • Size: 500 chars       │
│  • Overlap: 100 chars    │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Generate Embeddings     │
│  via Ollama API          │
│  Model: nomic-embed-text │
│  Output: 768-dim vectors │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Store in ChromaDB       │
│  • Embeddings            │
│  • Original text chunks  │
│  • Metadata              │
└────────┬─────────────────┘
         │
         ▼
    ✓ Success!
  Document indexed
  & searchable
```

---

## Data Flow for Query Processing (RAG Pipeline)

```
User asks question
        │
        ▼
┌──────────────────────────┐
│  Encode Query to Vector  │
│  via Ollama API          │
│  nomic-embed-text model  │
│  Output: 768-dim vector  │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Vector Similarity Search│
│  in ChromaDB             │
│  Metric: Cosine distance │
│  Top-K: 3 results        │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Retrieve Chunks         │
│  & Metadata              │
│  (top 3 most relevant)   │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Format Context          │
│  • Include chunk scores  │
│  • Clean formatting      │
│  • Maintain readability  │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Create Prompt           │
│                          │
│  "You are helpful..."    │
│  + [Retrieved context]   │
│  + [User question]       │
│  "Answer clearly..."     │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Send to Ollama API      │
│  Model: llama3           │
│  Timeout: 120 seconds    │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  LLM Generates Answer    │
│  Processing...           │
│  (10-60 seconds typical) │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────┐
│  Return to Frontend      │
│  • Success flag          │
│  • Generated answer      │
│  • Metadata              │
└────────┬─────────────────┘
         │
         ▼
  Display in Streamlit
  UI to user
```

---

## Component Responsibilities

### Backend Modules

```
config.py
─────────
Purpose: Centralized configuration management
Key Responsibilities:
  • Define all system settings
  • Path configuration
  • Model names & URLs
  • API settings
  • Chunk sizes & retrieval params
  • Environment variable loading

Exports:
  • settings: Global Settings object


embeddings.py
─────────────
Purpose: Embeddings model wrapper
Key Responsibilities:
  • Initialize Ollama embeddings client
  • Convert text to vector embeddings
  • Handle embedding API calls
  • Error handling for embedding failures

Main Class:
  • OllamaEmbeddings
    - embed_documents(): List[str] → List[List[float]]
    - embed_query(): str → List[float]


ingest.py
─────────
Purpose: Document ingestion pipeline
Key Responsibilities:
  • Load PDF files
  • Extract text via PyPDF
  • Split text into chunks
  • Generate embeddings for chunks
  • Store in ChromaDB
  • Manage document lifecycle

Main Class:
  • DocumentIngestionPipeline
    - load_pdf(): Load & extract text
    - split_text_into_chunks(): Create overlapping chunks
    - ingest_pdf(): Complete pipeline
    - list_documents(): Get all documents
    - clear_database(): Clean database


rag_pipeline.py
───────────────
Purpose: Query processing and answer generation
Key Responsibilities:
  • Connect to ChromaDB
  • Perform vector similarity search
  • Retrieve relevant documents
  • Format context for LLM
  • Query LLM with context
  • Handle LLM responses

Main Class:
  • RAGPipeline
    - retrieve_relevant_documents(): Find similar chunks
    - format_context(): Prepare context string
    - query_llm(): Send to LLM
    - process_query(): Complete pipeline


main.py
───────
Purpose: FastAPI application & HTTP endpoints
Key Responsibilities:
  • Create FastAPI app
  • Define REST endpoints
  • Handle file uploads
  • Validate requests
  • Return JSON responses
  • Manage CORS
  • Logging

Endpoints:
  • GET  /health        - Health check
  • POST /upload        - Upload PDF
  • POST /query         - Query documents
  • GET  /documents     - List documents
  • DELETE /documents   - Clear database
```

### Frontend

```
frontend/app.py
───────────────
Purpose: Streamlit user interface
Key Responsibilities:
  • Display chat interface
  • Handle file uploads
  • Send queries to backend
  • Display responses
  • Show chat history
  • Manage documents
  • Health monitoring

Key Features:
  • 3 main tabs (Chat, Upload, Manage)
  • Session state for chat history
  • Real-time progress display
  • Error handling & user feedback
```

---

## Database Schema

### ChromaDB Collection Structure

```
Collection: ai_documents
├── Embedding Space: 768-dimensional vectors (nomic-embed-text)
├── Distance Metric: Cosine similarity
│
├── Document 1
│   ├── Chunk 1
│   │   ├── id: "document1_abc12345_0"
│   │   ├── embedding: [float] (768 dims)
│   │   ├── document: "Text of chunk..."
│   │   └── metadata:
│   │       ├── document_name: "document1.pdf"
│   │       ├── chunk_index: 0
│   │       └── chunk_size: 512
│   │
│   ├── Chunk 2
│   │   ├── id: "document1_def67890_1"
│   │   ├── embedding: [float] (768 dims)
│   │   ├── document: "More text..."
│   │   └── metadata:
│   │       ├── document_name: "document1.pdf"
│   │       ├── chunk_index: 1
│   │       └── chunk_size: 485
│   │
│   └── Chunk N...
│
├── Document 2...
│   └── Chunks...
│
└── ...
```

---

## API Request/Response Examples

### Upload Document
```
POST /upload
Content-Type: multipart/form-data

File: example.pdf (binary)

Response:
{
  "success": true,
  "document_name": "example.pdf",
  "chunks_created": 42,
  "error": null
}
```

### Query Documents
```
POST /query
Content-Type: application/json

{
  "query": "What is the main topic?"
}

Response:
{
  "success": true,
  "query": "What is the main topic?",
  "answer": "Based on the provided context...",
  "error": null
}
```

### List Documents
```
GET /documents

Response:
{
  "documents": ["report.pdf", "whitepaper.pdf"],
  "count": 2
}
```

---

## Technology Stack Details

### Python 3.10+
- Modern async/await support
- Type hints throughout
- f-string formatting

### FastAPI
- Async request handling
- Automatic API documentation (Swagger)
- Built-in CORS middleware
- Pydantic validation

### Streamlit
- Pure Python UI
- Hot reload on code changes
- Session state management
- Built-in file handling

### ChromaDB
- Local vector database
- Persistent storage with DuckDB+Parquet
- Fast cosine similarity search
- Metadata support

### Ollama
- Local model hosting
- REST API interface
- Multi-model support
- GPU acceleration (optional)

### LangChain
- Prompt management
- Chain composition
- Vector store integration
- Text splitter utilities

### PyPDF
- PDF text extraction
- Page-by-page processing
- Metadata handling

---

## Performance Characteristics

### Document Ingestion
- **PDF Loading**: ~100-500ms per page
- **Text Extraction**: ~10-50ms per page
- **Chunking**: ~1ms per chunk
- **Embedding**: ~100-500ms per chunk
- **Storage**: ~1-10ms per chunk

Total for typical 10-page PDF: 30-60 seconds

### Query Processing
- **Query Embedding**: ~100-500ms
- **Vector Search**: <100ms (ChromaDB is fast)
- **Context Formatting**: <10ms
- **LLM Inference**: 10-60 seconds (varies by response length)

Total per query: 10-60 seconds (mostly LLM time)

### Memory Usage
- **Backend**: ~200-500MB
- **Ollama models**: ~4-5GB (loaded in memory)
- **ChromaDB cache**: ~100-200MB
- **Typical chat history**: <10MB

Total: ~5-6GB (mostly model weights)

---

## Error Handling & Logging

### Logging Levels
- `DEBUG`: Detailed technical info (disabled by default)
- `INFO`: General operation info (enabled by default)
- `WARNING`: Exceptional conditions (enabled)
- `ERROR`: Problems that need attention (enabled)

### Common Error Scenarios

```
1. Ollama Not Running
   → Error message: "Cannot connect to Ollama"
   → Resolution: Start Ollama: ollama serve

2. No Documents Uploaded
   → Error message: "No relevant documents found"
   → Resolution: Upload documents first

3. Invalid PDF Format
   → Error message: "Error loading PDF"
   → Resolution: Ensure PDF is valid/readable

4. Port Already in Use
   → Error message: "Address already in use"
   → Resolution: Use different port or kill process

5. Out of Memory
   → Error message: "Memory allocation failed"
   → Resolution: Reduce chunk size or close other apps
```

---

## Configuration & Customization

### Key Settings (backend/config.py)
```python
CHUNK_SIZE = 500              # Characters per chunk
CHUNK_OVERLAP = 100           # Overlap between chunks
TOP_K_RETRIEVAL = 3           # Documents to retrieve
EMBEDDING_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3"
OLLAMA_BASE_URL = "http://localhost:11434"
CHROMA_COLLECTION_NAME = "ai_documents"
```

### Customization Examples

**For longer documents, increase chunk size:**
```python
CHUNK_SIZE = 1000  # Instead of 500
```

**For more context, increase TOP_K:**
```python
TOP_K_RETRIEVAL = 5  # Instead of 3
```

**For different LLM model:**
```python
LLM_MODEL = "mistral"  # Requires: ollama pull mistral
```

---

## Deployment Considerations

### Local Development (Current Setup)
- Single machine, all services local
- Perfect for prototyping & testing
- No network latency

### Future Scalability
- Separate backend & Ollama servers
- Redis for caching
- Load balancer (Nginx)
- Multiple ChromaDB replicas
- Kubernetes orchestration

---

**This architecture enables a scalable, modular AI document chatbot system!**

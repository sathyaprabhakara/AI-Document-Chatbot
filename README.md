# AI Document Chatbot - Chat with Your PDFs

A complete local AI-powered document chatbot that allows you to upload PDF files and ask questions about them using Retrieval Augmented Generation (RAG).

## Features

✅ **PDF Upload & Processing** - Upload multiple PDF documents and extract text automatically
✅ **Intelligent Retrieval** - Similarity search to find relevant document sections
✅ **Local LLM Integration** - Uses Ollama with llama3 model for completely local inference
✅ **Semantic Search** - Vector embeddings for accurate context retrieval
✅ **Vector Database** - ChromaDB for persistent embedding storage
✅ **Simple Chat Interface** - Streamlit frontend for easy interaction
✅ **RESTful API** - FastAPI backend with complete documentation
✅ **Error Handling & Logging** - Comprehensive error handling and detailed logging

## Architecture Overview

The system implements a complete RAG (Retrieval Augmented Generation) pipeline:

```
User Query
    ↓
[Embedding Generation] → Converting question to vector
    ↓
[Vector Similarity Search] → Finding top-k relevant chunks
    ↓
[Context Formatting] → Organizing retrieved documents
    ↓
[LLM Generation] → Ollama llama3 model generates answer
    ↓
Response to User
```

### Tech Stack

- **Backend Framework**: FastAPI (Python web framework)
- **Frontend**: Streamlit (interactive web UI)
- **GenAI Framework**: LangChain (prompt management & chains)
- **Vector Database**: ChromaDB (local persistent storage)
- **LLM Runtime**: Ollama (local model inference)
- **LLM Model**: llama3 (7B parameter model)
- **Document Processing**: PyPDF (text extraction from PDFs)
- **Embeddings**: Ollama nomic-embed-text (local embeddings)

## Project Structure

```
ai-doc-chatbot/
│
├── backend/
│   ├── main.py              # FastAPI application & endpoints
│   ├── config.py            # Configuration & settings
│   ├── ingest.py           # PDF loading, chunking, embedding storage
│   ├── rag_pipeline.py     # RAG query processing pipeline
│   ├── embeddings.py       # Embedding model initialization
│
├── frontend/
│   └── app.py              # Streamlit chat interface
│
├── data/
│   └── documents/          # Uploaded PDF files
│
├── vector_db/              # ChromaDB persistent storage
│
├── requirements.txt        # Python dependencies
│
└── README.md               # This file
```

## Setup Instructions

### Prerequisites

- Python 3.10 or higher
- Ollama (for local LLM)
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Install Ollama

Download and install Ollama from [https://ollama.ai](https://ollama.ai)

### Step 3: Pull the llama3 Model

Open a terminal and run:

```bash
ollama pull llama3
```

This downloads the llama3 model (~4.5GB). First run will take time depending on your internet.

### Step 4: Start Ollama Server

In a separate terminal, run:

```bash
ollama serve
```

This starts the Ollama API server on `http://localhost:11434`

You should see output like:
```
Starting Ollama...
Serving on http://0.0.0.0:11434
```

### Step 5: Install Embedding Model

In another terminal, run:

```bash
ollama pull nomic-embed-text
```

This downloads the embedding model (~275MB).

### Step 6: Start Backend Server

In a new terminal, from the project root:

```bash
uvicorn backend.main:app --reload
```

You should see:
```
Uvicorn running on http://127.0.0.1:8000
```

Backend API documentation available at: `http://localhost:8000/docs`

### Step 7: Start Frontend

In another terminal, from the project root:

```bash
streamlit run frontend/app.py
```

You should see:
```
👉 Local URL: http://localhost:8501
```

Open your browser and go to `http://localhost:8501`

## Usage Guide

### Uploading Documents

1. Go to the **📤 Upload Documents** tab
2. Click "Choose PDF files" and select one or more PDFs
3. Click **📤 Upload and Process** button
4. Wait for processing to complete

The system will:
- Extract text from each PDF page
- Split text into 500-character chunks with 100-character overlap
- Generate embeddings for each chunk using nomic-embed-text
- Store everything in ChromaDB database

### Asking Questions

1. Go to the **💬 Chat** tab
2. Type your question in the text box
3. Click **Send**
4. The system will:
   - Convert your question to an embedding
   - Search ChromaDB for the top 3 most relevant chunks
   - Send the chunks + your question to llama3
   - Display the AI-generated answer

### Managing Documents

1. Go to the **📋 Manage Documents** tab
2. View all uploaded documents
3. Click **🗑️ Clear All** to delete everything from the database

## Example Queries

After uploading documents, try asking:

- "What is the main topic of this document?"
- "Who are the key people mentioned?"
- "What are the main conclusions?"
- "Summarize the document in 3 sentences"
- "What are the key findings?"
- "Explain [specific term] from the document"

## API Endpoints

### Health Check
```
GET /health
Returns: {"status": "healthy", "message": "..."}
```

### Upload Document
```
POST /upload
Body: FormData with 'file' (PDF)
Returns: {
  "success": bool,
  "document_name": str,
  "chunks_created": int,
  "error": str | null
}
```

### Query Documents
```
POST /query
Body: {"query": "your question"}
Returns: {
  "success": bool,
  "query": str,
  "answer": str | null,
  "error": str | null
}
```

### List Documents
```
GET /documents
Returns: {
  "documents": [list of document names],
  "count": int
}
```

### Clear Database
```
DELETE /documents
Returns: {"success": bool, "message": str}
```

## System Prompt

The LLM is prompted with the following system message to ensure it only uses provided context:

```
You are a helpful assistant. Answer ONLY using the provided context.

Context:
[Retrieved document chunks]

Question:
[User question]

Answer clearly.
```

This ensures the LLM doesn't use its training data knowledge and only relies on the uploaded documents.

## Configuration

Edit `backend/config.py` to customize:

- `CHUNK_SIZE` - Number of characters per chunk (default: 500)
- `CHUNK_OVERLAP` - Character overlap between chunks (default: 100)
- `TOP_K_RETRIEVAL` - Number of documents to retrieve (default: 3)
- `OLLAMA_BASE_URL` - Ollama API endpoint (default: http://localhost:11434)
- `LLM_MODEL` - LLM model name (default: llama3)
- `EMBEDDING_MODEL` - Embedding model (default: nomic-embed-text)

## Environment Variables (Optional)

Create a `.env` file in the project root:

```
OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=llama3
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

## Troubleshooting

### "Cannot connect to Ollama" error

1. Make sure Ollama is running: `ollama serve`
2. Check if Ollama is accessible: `curl http://localhost:11434/api/tags`
3. Verify the address in backend/config.py matches your Ollama server

### "No documents found" error

1. Go to **📋 Manage Documents** tab
2. Check if documents are listed
3. If no documents, upload PDFs in **📤 Upload Documents** tab
4. Wait for processing to complete

### Slow responses

- First query takes longer (model loading)
- Large PDFs take longer to process
- Reduce `CHUNK_SIZE` in config.py for faster processing

### Out of memory errors

- Reduce `CHUNK_SIZE` to smaller values
- Process fewer documents at once
- Reduce `TOP_K_RETRIEVAL` to retrieve fewer chunks

### Backend won't start

1. Check Python version: `python --version` (need 3.10+)
2. Verify dependencies: `pip list | grep fastapi`
3. Check if port 8000 is available
4. Run with logging: `python -m uvicorn backend.main:app --reload --log-level debug`

## Performance Notes

- **First Run**: Loading the llama3 model takes time (may be 30+ seconds)
- **Embedding Generation**: Each document chunk takes ~100-500ms to embed
- **Vector Search**: Search in ChromaDB is very fast (<1 second)
- **LLM Generation**: Depends on response length and hardware (10-60 seconds typically)

## Limitations

- Requires significant disk space (models: ~5GB)
- GPU recommended but not required (CPU mode slower)
- Internet required only for initial model downloads
- Works fully offline after models are downloaded

## Future Enhancements

- [ ] Multi-language support
- [ ] Document summarization
- [ ] Export conversation history
- [ ] Multiple vector database backends
- [ ] Custom model selection
- [ ] Advanced chunking strategies (semantic)
- [ ] Web UI themes
- [ ] User authentication

## License

MIT License - Feel free to use and modify

## Support

For issues or questions, check:
1. The troubleshooting section above
2. Ollama documentation: https://ollama.ai
3. LangChain documentation: https://python.langchain.com
4. ChromaDB documentation: https://docs.trychroma.com

---

**Happy chatting with your PDFs! 🚀**

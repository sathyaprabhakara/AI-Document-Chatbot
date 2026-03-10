# Quick Setup Guide - AI Document Chatbot

## macOS Setup (Fastest)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install Ollama
```bash
# Using Homebrew
brew install ollama

# Or download from: https://ollama.ai
```

### 3. Pull Models
```bash
# Terminal 1: Start Ollama server
ollama serve

# Terminal 2: Pull the models (while Ollama is running)
ollama pull llama3
ollama pull nomic-embed-text
```

### 4. Start Backend
```bash
# Terminal 3
uvicorn backend.main:app --reload
```

### 5. Start Frontend
```bash
# Terminal 4
streamlit run frontend/app.py
```

### 6. Open in Browser
```
http://localhost:8501
```

---

## Windows Setup

### 1. Install Python 3.10+
- Download from: https://www.python.org/downloads/
- **Important:** Check "Add Python to PATH" during installation

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install Ollama
- Download from: https://ollama.ai
- Run the installer
- Add Ollama to PATH (usually automatic)

### 4. Pull Models
Open Command Prompt (cmd.exe) or PowerShell:

```bash
REM Terminal 1: Start Ollama
ollama serve

REM Terminal 2: Pull models (while Ollama is running)
ollama pull llama3
ollama pull nomic-embed-text
```

### 5. Start Backend
```bash
REM Terminal 3
uvicorn backend.main:app --reload
```

### 6. Start Frontend
```bash
REM Terminal 4
streamlit run frontend/app.py
```

### 7. Open in Browser
```
http://localhost:8501
```

---

## Linux Setup

### 1. Install Python 3.10+
```bash
sudo apt update
sudo apt install python3.10 python3-pip
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install Ollama
```bash
curl https://ollama.ai/install.sh | sh
```

### 4. Pull Models
```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Pull models
ollama pull llama3
ollama pull nomic-embed-text
```

### 5. Start Backend
```bash
# Terminal 3
uvicorn backend.main:app --reload
```

### 6. Start Frontend
```bash
# Terminal 4
streamlit run frontend/app.py
```

### 7. Open in Browser
```
http://localhost:8501
```

---

## Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'fastapi'"
**Solution:** Make sure you installed requirements.txt
```bash
pip install -r requirements.txt
```

### Issue: "Cannot connect to Ollama"
**Solution:** Make sure Ollama is running
```bash
ollama serve  # Start in a separate terminal
```

### Issue: "Ollama not found"
**Solution:** Ollama is not installed or not in PATH
- Download from https://ollama.ai
- Verify installation: `ollama --version`

### Issue: Backend won't start on port 8000
**Solution:** Port 8000 is already in use
```bash
# Use a different port
uvicorn backend.main:app --reload --port 8001
```

### Issue: Streamlit shows "Backend connection refused"
**Solution:** Make sure backend is running
```bash
# In a fresh terminal
uvicorn backend.main:app --reload
```

### Issue: LLM responses are very slow
**Solution:** This is normal for first run (model loading)
- Subsequent queries will be faster
- Consider using a GPU for faster inference
- Check system resources (CPU/RAM)

### Issue: "CUDA out of memory"
**Solution:** GPU memory error
- Use CPU mode (slower but works)
- Reduce number of concurrent queries
- Check Ollama GPU settings

---

## Verification Checklist

- [ ] Python 3.10+ installed
- [ ] pip install -r requirements.txt successful
- [ ] Ollama installed and running
- [ ] `ollama pull llama3` successful
- [ ] `ollama pull nomic-embed-text` successful
- [ ] Backend starts: `uvicorn backend.main:app --reload`
- [ ] Backend health check OK: `http://localhost:8000/health`
- [ ] Frontend starts: `streamlit run frontend/app.py`
- [ ] Frontend accessible: `http://localhost:8501`

---

## File Structure Verification

```
ai-doc-chatbot/
├── backend/
│   ├── __init__.py
│   ├── main.py          ✓ FastAPI app
│   ├── config.py        ✓ Configuration
│   ├── ingest.py        ✓ Document ingestion
│   ├── rag_pipeline.py  ✓ RAG processing
│   └── embeddings.py    ✓ Embedding model
├── frontend/
│   ├── __init__.py
│   └── app.py           ✓ Streamlit UI
├── data/
│   └── documents/       ✓ PDF storage
├── vector_db/           ✓ ChromaDB storage
├── requirements.txt     ✓ Dependencies
├── README.md            ✓ Full documentation
└── QUICKSTART.md        ✓ This file
```

---

## Next Steps After Setup

1. **Upload a PDF**
   - Go to "📤 Upload Documents" tab
   - Choose a PDF file
   - Click "📤 Upload and Process"

2. **Ask Questions**
   - Go to "💬 Chat" tab
   - Type any question about your document
   - Click "Send"

3. **Manage Documents**
   - Go to "📋 Manage Documents" tab
   - View all uploaded documents
   - Clear database if needed

---

## API Documentation

Once backend is running, visit:
```
http://localhost:8000/docs
```

This shows interactive Swagger UI for all endpoints.

---

## Environment Variables (Optional)

Create `.env` file in project root:

```
OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=llama3
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

---

## Performance Tips

- **First run**: Model loading takes time (be patient)
- **Large PDFs**: Split into smaller files for faster processing
- **GPU**: Faster responses if you have NVIDIA/AMD GPU
- **Memory**: Ensure 8GB+ available RAM
- **Storage**: ~5GB disk space for models

---

## Getting Help

1. Check README.md for detailed information
2. Check backend logs: `uvicorn backend.main:app --reload --log-level debug`
3. Check Ollama status: `curl http://localhost:11434/api/tags`
4. Verify all services running:
   - Ollama: `http://localhost:11434/api/tags`
   - Backend: `http://localhost:8000/health`
   - Frontend: `http://localhost:8501`

---

**You're all set! Start chatting with your PDFs! 🚀**

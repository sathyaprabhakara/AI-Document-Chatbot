# 🎯 QUICK REFERENCE CARD

Print this or keep handy while using the system.

---

## 🚀 START HERE (Choose Your OS)

### macOS / Linux (Fastest)
```bash
# 1. Install one time
pip install -r requirements.txt
brew install ollama  # macOS only

# 2. Start services (in separate terminals)
ollama serve                          # Terminal 1
ollama pull llama3 & ollama pull nomic-embed-text  # While T1 runs
uvicorn backend.main:app --reload    # Terminal 2
streamlit run frontend/app.py         # Terminal 3

# 3. Open browser
http://localhost:8501
```

### Windows
```bash
# 1. Download Ollama: https://ollama.ai (run installer)
# 2. Install Python: https://python.org (check "Add to PATH")

# 3. In Command Prompt
pip install -r requirements.txt

# 4. Start services (in separate terminals)
ollama serve                          # Terminal 1
REM Then (while T1 runs)
ollama pull llama3
ollama pull nomic-embed-text
uvicorn backend.main:app --reload    # Terminal 2
streamlit run frontend/app.py         # Terminal 3

# 5. Open browser
http://localhost:8501
```

---

## 📍 SYSTEM ADDRESSES

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:8501 | Main UI |
| Backend | http://localhost:8000 | REST API |
| API Docs | http://localhost:8000/docs | Swagger |
| Health | http://localhost:8000/health | Status |

---

## 🎨 FRONTEND TABS

| Tab | Purpose | How to Use |
|-----|---------|-----------|
| 💬 Chat | Ask questions | Type question → Click Send |
| 📤 Upload | Upload PDFs | Click → Select files → Upload |
| 📋 Manage | View documents | See list or clear all |

---

## 📡 API ENDPOINTS

```bash
# Health Check
curl http://localhost:8000/health

# Upload Document
curl -X POST -F "file=@document.pdf" \
  http://localhost:8000/upload

# Ask Question
curl -X POST -H "Content-Type: application/json" \
  -d '{"query":"What is this about?"}' \
  http://localhost:8000/query

# List Documents
curl http://localhost:8000/documents

# Clear Database
curl -X DELETE http://localhost:8000/documents
```

---

## 🔧 CONFIGURATION (backend/config.py)

```python
CHUNK_SIZE = 500           # ← Increase for longer docs
CHUNK_OVERLAP = 100        # ← Increase for more context
TOP_K_RETRIEVAL = 3        # ← Increase for more chunks
LLM_MODEL = "llama3"       # ← Change LLM model
EMBEDDING_MODEL = "nomic-embed-text"
OLLAMA_BASE_URL = "http://localhost:11434"
API_PORT = 8000            # ← Change API port if needed
```

---

## ⚡ COMMON ISSUES & FIXES

| Problem | Solution |
|---------|----------|
| "Cannot connect to Ollama" | Run `ollama serve` |
| "Port 8000 in use" | Change `API_PORT` in config.py |
| "No documents found" | Upload PDFs first |
| "ModuleNotFoundError" | `pip install -r requirements.txt` |
| Backend won't start | Check Python 3.10+, port available |
| Frontend won't load | Check backend is running |
| Slow responses | Normal - LLM takes time |

---

## 📊 EXPECTED TIMINGS

| Operation | Time |
|-----------|------|
| Python setup | 2-5 min |
| Ollama install | 5 min |
| Download llama3 | 10-20 min |
| Download embeddings | 2-5 min |
| Start services | 1 min |
| Upload 10-page PDF | 30-60 sec |
| Answer question | 10-60 sec |
| Vector search | <100ms |

---

## 🧪 QUICK TEST

After setup, verify with:

```bash
# 1. Check health
curl http://localhost:8000/health

# 2. Upload test PDF
python -c "
import requests
with open('test.pdf', 'rb') as f:
    r = requests.post(
        'http://localhost:8000/upload',
        files={'file': f}
    )
    print(r.json())
"

# 3. Ask question
curl -X POST -H "Content-Type: application/json" \
  -d '{"query":"What is this?"}' \
  http://localhost:8000/query

# 4. List documents
curl http://localhost:8000/documents
```

---

## 📚 DOCUMENTATION MAP

```
Need...? → Read...?

Getting started       → QUICKSTART.md
Full guide           → README.md
How it works         → ARCHITECTURE.md
Visual reference     → VISUAL_GUIDE.md
Verify it works      → TESTING.md
Project status       → PROJECT_SUMMARY.md
Find anything        → INDEX.md
This card            → QUICK_REFERENCE.md
```

---

## 🎯 EXAMPLE QUERIES

```
"What is the main topic?"
"Who are the key people?"
"Summarize in 3 points"
"What problems are discussed?"
"What solutions are proposed?"
"When was this written?"
"What data is mentioned?"
"Explain [term] from document"
"Compare section A and B"
"What are the conclusions?"
```

---

## 🔍 ENVIRONMENT VARIABLES

Create `.env` file to override defaults:

```
OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=llama3
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

---

## 📁 PROJECT STRUCTURE

```
ai-doc-chatbot/
├── backend/              ← REST API
│   ├── main.py
│   ├── ingest.py        ← PDF processing
│   ├── rag_pipeline.py  ← Query processing
│   ├── embeddings.py
│   ├── config.py
│   └── __init__.py
├── frontend/
│   ├── app.py           ← Streamlit UI
│   └── __init__.py
├── data/documents/      ← PDF uploads go here
├── vector_db/           ← Database storage (auto)
├── requirements.txt     ← Install: pip install -r
├── setup.sh             ← Helper script
└── [7 Documentation files]
```

---

## 🔐 SECURITY NOTES

✅ Only PDFs accepted
✅ Input validated
✅ Error messages don't leak info
✅ No data sent to cloud
✅ Works fully offline (after setup)

---

## 💾 STORAGE NEEDS

| Item | Size |
|------|------|
| llama3 model | 3.9 GB |
| Embeddings model | 274 MB |
| Code & docs | ~50 MB |
| Per 1000 chunks | ~1-10 MB |
| **Total** | **~5 GB** |

---

## 🖥️ SYSTEM REQUIREMENTS

- **OS:** macOS, Windows, or Linux
- **Python:** 3.10+ (check: `python --version`)
- **RAM:** 8GB+ (6GB models, 2GB system)
- **Disk:** 5GB+ (for models)
- **Internet:** For setup only

---

## 🚀 QUICK WORKFLOW

### First Time
```
1. Setup (30 min): Install, download models
2. Start services (3 terminals)
3. Open UI (http://localhost:8501)
4. Upload PDF (30-60 sec)
5. Ask question (10-60 sec)
6. See answer ✅
```

### Regular Use
```
1. Start services (if not running)
2. Open http://localhost:8501
3. Upload PDFs (if new)
4. Ask questions
5. View answers
```

---

## 📞 GETTING HELP

| If... | Try... |
|-------|--------|
| Setup stuck | QUICKSTART.md |
| Error message | README.md Troubleshooting |
| Want to understand | ARCHITECTURE.md |
| Need visual | VISUAL_GUIDE.md |
| Verify working | TESTING.md |
| Can't find file | INDEX.md |

---

## 🎓 LEARNING RESOURCES

- **LangChain:** https://python.langchain.com
- **ChromaDB:** https://docs.trychroma.com
- **Ollama:** https://ollama.ai
- **FastAPI:** https://fastapi.tiangolo.com
- **Streamlit:** https://docs.streamlit.io

---

## ✅ SUCCESS CHECKLIST

- [ ] All 3 services running (Ollama, Backend, Frontend)
- [ ] Frontend loads at http://localhost:8501
- [ ] Can upload PDF
- [ ] PDF appears in document list
- [ ] Can ask question
- [ ] Answer appears in chat
- [ ] Answer is based on document content

---

## 🔄 SERVICE MANAGEMENT

### Start Services
```bash
# Terminal 1
ollama serve

# Terminal 2 (while 1 runs)
uvicorn backend.main:app --reload

# Terminal 3
streamlit run frontend/app.py
```

### Stop Services
```bash
# In each terminal
Ctrl + C

# Or kill processes
pkill ollama        # macOS/Linux
pkill -f uvicorn    # macOS/Linux
pkill -f streamlit  # macOS/Linux
```

### Restart Services
- Stop all (Ctrl+C)
- Start in reverse order
- Frontend may need F5 refresh

---

## 🎯 PERFORMANCE TIPS

1. **Faster uploads:** Use smaller PDFs
2. **Better answers:** More specific questions
3. **Faster responses:** GPU helps (optional)
4. **Less memory:** Reduce CHUNK_SIZE
5. **Different answers:** Try different questions

---

## 🔐 DATA MANAGEMENT

### Upload Documents
- Via "📤 Upload Documents" tab
- Or REST API: `POST /upload`
- Files stored in `data/documents/`

### View Documents
- Via "📋 Manage Documents" tab
- Or REST API: `GET /documents`

### Delete Documents
- Via "🗑️ Clear All" button
- Or REST API: `DELETE /documents`

---

## 📈 SCALING UP

### More Documents
- Upload multiple PDFs
- All indexed in database
- Queries search all

### Larger PDFs
- Increase `CHUNK_SIZE`
- Adjust `CHUNK_OVERLAP`
- Restart backend

### Better Answers
- Try different models: `OLLAMA_BASE_URL`
- Increase `TOP_K_RETRIEVAL`
- Ask more specific questions

---

**Print this card for quick reference!**

*Full documentation: See README.md or INDEX.md*

---

*Last Updated: March 10, 2026*
*Format: Single-page quick reference*

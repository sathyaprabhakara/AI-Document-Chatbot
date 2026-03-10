# 🧪 Testing & Verification Guide

Complete testing checklist to ensure the AI Document Chatbot works correctly.

---

## ✅ Pre-Setup Verification

Before you begin, verify your system:

```bash
# Check Python version (3.10+)
python --version

# Should show: Python 3.10.x or higher
# If not, install from https://python.org

# Check if pip is available
pip --version

# Should show: pip 20.x+

# Check disk space (5GB+ needed)
df -h /  # macOS/Linux
dir C:\  # Windows

# Check RAM (8GB+ recommended)
system_info  # Windows
sysctl -n hw.memsize  # macOS (in bytes, divide by 1e9)
```

---

## 📋 Step-by-Step Setup Verification

### Phase 1: Python Dependencies

```bash
# Run this command
pip install -r requirements.txt

# Expected: All packages install successfully
# If error: Check Python version and pip
# If slow: Patient - might take 5-10 minutes
```

**Verification:**
```bash
# Verify key packages are installed
pip list | grep -E "fastapi|streamlit|chromadb|pypdf|ollama"

# Expected output should show:
# - fastapi (0.104.1 or newer)
# - streamlit (1.28.1 or newer)
# - chromadb (0.4.18 or newer)
# - pypdf (3.17.1 or newer)
```

### Phase 2: Ollama Installation

```bash
# Check if Ollama is installed
ollama --version

# Expected: ollama version 0.x.x

# If not installed:
# macOS: brew install ollama
# Windows: Download from https://ollama.ai
# Linux: curl https://ollama.ai/install.sh | sh
```

**Verification:**
```bash
# Verify Ollama can run
ollama --version

# Should show version
```

### Phase 3: Pull LLM Models

```bash
# Terminal 1: Start Ollama server
ollama serve

# Expected: "Listening on 127.0.0.1:11434"

# Terminal 2: Pull models (while Terminal 1 runs)
ollama pull llama3
ollama pull nomic-embed-text

# Expected: Model downloads (may take 10-20 minutes)
# Watch for: Downloading... 100%
```

**Verification:**
```bash
# Check if models are available
ollama list

# Expected output should show:
# NAME                    ID                      SIZE      MODIFIED
# llama3                  36298...                3.9 GB    2 minutes ago
# nomic-embed-text        686e...                  274 MB   1 minute ago
```

### Phase 4: Backend Server

```bash
# Terminal 3: Start backend
cd /path/to/AI\ Document\ Chatbot
uvicorn backend.main:app --reload

# Expected:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Application startup complete
```

**Verification:**
```bash
# In another terminal, check backend health
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","message":"AI Document Chatbot backend is running"}

# Or open in browser:
# http://localhost:8000/health

# Or view API docs:
# http://localhost:8000/docs
```

### Phase 5: Frontend

```bash
# Terminal 4: Start frontend
streamlit run frontend/app.py

# Expected:
# You can now view your Streamlit app in your browser.
# Local URL: http://localhost:8501
```

**Verification:**
```bash
# Open in browser:
# http://localhost:8501

# Expected:
# Streamlit UI loads with 3 tabs:
# - 💬 Chat
# - 📤 Upload Documents
# - 📋 Manage Documents
```

---

## 🧪 Functional Testing

### Test 1: Document Upload

**Steps:**
1. Go to "📤 Upload Documents" tab
2. Click "Choose PDF files"
3. Select a PDF from your computer
4. Click "📤 Upload and Process"
5. Wait for completion

**Expected Results:**
- ✅ File uploads without error
- ✅ Processing shows progress
- ✅ Success message appears
- ✅ Number of chunks displayed
- ✅ Message: "All documents processed successfully!"

**Troubleshooting:**
- If upload fails: Check PDF is valid (not corrupted)
- If slow: Large PDF - be patient (30-60 seconds)
- If error: Check backend is running

### Test 2: Query Processing

**Steps:**
1. Go to "💬 Chat" tab
2. Type a question: "What is this document about?"
3. Click "Send" button
4. Wait for response

**Expected Results:**
- ✅ Question appears in chat
- ✅ Spinner shows "Processing your question..."
- ✅ Answer appears after 10-60 seconds
- ✅ Answer is based on document content

**Troubleshooting:**
- If slow: LLM inference takes time (normal)
- If no answer: Check document was uploaded
- If error: Check Ollama is running

### Test 3: Multiple Questions

**Steps:**
1. Ask 3 different questions about same document
2. Verify chat history shows all Q&A
3. Each answer should be unique and content-specific

**Expected Results:**
- ✅ All questions appear in order
- ✅ All answers appear in order
- ✅ Chat history maintains throughout session
- ✅ Answers vary based on questions

### Test 4: Multiple Documents

**Steps:**
1. Upload a second PDF
2. Ask question about first document
3. Ask question about second document
4. Ask question that applies to both

**Expected Results:**
- ✅ Both documents upload successfully
- ✅ Answers mention relevant document
- ✅ System searches across all documents
- ✅ Top 3 most relevant chunks returned

### Test 5: Document Management

**Steps:**
1. Go to "📋 Manage Documents" tab
2. Click "🔄 Refresh List"
3. Verify documents are listed
4. Click "🗑️ Clear All"
5. Confirm deletion

**Expected Results:**
- ✅ Document list shows all uploads
- ✅ Count is accurate
- ✅ Clear button removes all
- ✅ List becomes empty after clear

---

## 🔍 API Testing

### Test API Health

```bash
curl -X GET http://localhost:8000/health

# Expected response:
# {"status":"healthy","message":"AI Document Chatbot backend is running"}
```

### Test API Documents List

```bash
curl -X GET http://localhost:8000/documents

# Expected response:
# {"documents":["file1.pdf","file2.pdf"],"count":2}
```

### Test API Query

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query":"What is this about?"}'

# Expected response:
# {
#   "success": true,
#   "query": "What is this about?",
#   "answer": "Based on the provided context...",
#   "error": null
# }
```

### View Interactive API Docs

Open browser to: `http://localhost:8000/docs`

Expected:
- ✅ Swagger UI loads
- ✅ All 5 endpoints listed
- ✅ Can test endpoints directly
- ✅ Request/response schemas shown

---

## 📊 Performance Testing

### Test 1: Upload Performance

**Test:** Upload 10-page PDF

**Measure:**
```bash
# Note the time before and after
time ollama pull llama3

# Should complete in 30-60 seconds
# Depends on file size and system speed
```

### Test 2: Query Performance

**Test:** Ask 5 questions sequentially

**Measure:**
```bash
# Note response time for each query
# First query: 15-30 seconds (model warming up)
# Subsequent: 10-20 seconds (model already loaded)

# Check resource usage during query:
# macOS: Activity Monitor
# Windows: Task Manager
# Linux: top or htop
```

### Test 3: Memory Usage

**Monitor:**
```bash
# macOS
top -p $(pgrep ollama)        # Ollama process
top -p $(pgrep -f uvicorn)    # Backend process

# Windows
tasklist
taskmgr  # Task Manager

# Linux
ps aux | grep ollama
ps aux | grep uvicorn
```

**Expected:**
- Ollama: 4-5 GB
- Backend: 200-500 MB
- Streamlit: 100-200 MB
- Total: ~5-6 GB

---

## 🔐 Security Testing

### Test 1: File Upload Validation

```bash
# Try uploading non-PDF (should fail)
# - Test with .txt file → Should be rejected
# - Test with .docx file → Should be rejected
# - Test with .pdf file → Should succeed

# Expected: Only PDFs accepted
```

### Test 2: CORS Testing

```bash
# All endpoints should accept cross-origin requests
# Backend is configured with CORS middleware
# Test from different origin (shouldn't get CORS error)
```

### Test 3: Input Validation

```bash
# Send empty query:
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query":""}'

# Expected: 400 Bad Request error

# Send valid query:
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query":"What is this?"}'

# Expected: 200 Success with answer
```

---

## 🚨 Error Handling Tests

### Test 1: Ollama Not Running

**Steps:**
1. Stop Ollama server (Ctrl+C in Ollama terminal)
2. Try to ask a question
3. Observe error message

**Expected:**
- ✅ Clear error message
- ✅ Suggests starting Ollama
- ✅ Graceful failure (no crash)

### Test 2: Backend Not Running

**Steps:**
1. Stop backend (Ctrl+C in backend terminal)
2. Try to upload document or ask question
3. Frontend shows error

**Expected:**
- ✅ Clear connection error message
- ✅ Suggests restarting backend

### Test 3: No Documents Uploaded

**Steps:**
1. Clear all documents (in Manage tab)
2. Try to ask a question
3. Observe response

**Expected:**
- ✅ Error: "No relevant documents found"
- ✅ Message suggests uploading documents

### Test 4: Invalid PDF

**Steps:**
1. Create fake PDF file (corrupted)
2. Try to upload
3. Observe error

**Expected:**
- ✅ Upload fails gracefully
- ✅ Error message explains issue
- ✅ System doesn't crash

---

## 📈 Stress Testing (Optional)

### Test 1: Many Queries

```bash
# Ask 20 questions rapidly
# Measure:
# - Response times
# - Memory usage
# - CPU usage
# - Any errors

# Expected: System handles multiple queries
```

### Test 2: Large Documents

```bash
# Upload 100-page PDF
# Measure:
# - Upload time
# - Chunks created
# - Total vectors stored
# - Query performance

# Expected: System handles large documents
```

### Test 3: Many Documents

```bash
# Upload 10 PDFs
# Measure:
# - Total chunks
# - Database size
# - Query speed
# - Vector search performance

# Expected: Performance degrades gracefully
```

---

## ✅ Complete Verification Checklist

### Installation
- [ ] Python 3.10+ installed
- [ ] All pip dependencies installed
- [ ] Ollama installed
- [ ] llama3 model downloaded
- [ ] nomic-embed-text model downloaded

### Backend
- [ ] Backend starts without errors
- [ ] Health endpoint responds
- [ ] API docs load at /docs
- [ ] Backend handles requests

### Frontend
- [ ] Frontend starts without errors
- [ ] UI loads in browser
- [ ] 3 tabs visible
- [ ] No styling errors

### Functionality
- [ ] Can upload PDF
- [ ] Document appears in list
- [ ] Can ask question
- [ ] Answer appears correctly
- [ ] Multiple questions work
- [ ] Document management works

### Error Handling
- [ ] Wrong file type rejected
- [ ] Empty query rejected
- [ ] Ollama down error clear
- [ ] Backend down error clear
- [ ] No uncaught exceptions

### Performance
- [ ] Upload takes 30-60 seconds
- [ ] Query takes 10-60 seconds
- [ ] No memory leaks
- [ ] API responses fast
- [ ] UI remains responsive

---

## 🎯 Success Criteria

System is working correctly if:

✅ All services start without errors
✅ Frontend loads and shows all tabs
✅ Backend API responds to requests
✅ Can upload PDF successfully
✅ Uploaded document appears in list
✅ Can ask questions about document
✅ Answers are based on document content
✅ Response time is 10-60 seconds per query
✅ No memory errors or crashes
✅ Clear error messages if things fail

---

## 🔄 Regression Testing

After making changes, test:

1. **Core Functionality**
   - Document upload
   - Query processing
   - Response generation

2. **UI/UX**
   - All tabs load
   - Buttons work
   - Responses display
   - Chat history maintained

3. **Performance**
   - Upload time ~30-60 seconds
   - Query response ~10-60 seconds
   - No memory leaks

4. **Error Handling**
   - Invalid inputs rejected
   - Service down errors clear
   - No stack traces shown

---

## 📝 Test Report Template

```
# Test Date: YYYY-MM-DD
# Tester: [Name]
# System: [OS] [Version]

## Setup
- [ ] Dependencies installed
- [ ] Ollama running
- [ ] Backend running
- [ ] Frontend running

## Functional Tests
- [ ] Upload PDF: PASS/FAIL
- [ ] Query document: PASS/FAIL
- [ ] Multiple questions: PASS/FAIL
- [ ] Manage documents: PASS/FAIL

## Performance
- Upload time: __ seconds
- Query time: __ seconds
- Memory usage: __ MB
- Status: PASS/FAIL

## Issues Found
(List any bugs or issues)

## Notes
(Any observations or comments)
```

---

## 🎓 What to Monitor During Testing

1. **Terminal Output**
   - Watch for ERROR level logs
   - Check INFO logs for request flow

2. **Browser Console**
   - F12 to open developer tools
   - Check Console tab for JS errors
   - Check Network tab for API calls

3. **Resource Monitor**
   - CPU usage (should spike during processing)
   - Memory usage (should stay ~5-6 GB)
   - Disk I/O (should show activity during upload)

4. **Response Times**
   - Ollama model load: 5-15 seconds first time
   - Query embedding: 0.1-0.5 seconds
   - Vector search: <0.1 seconds
   - LLM inference: 10-60 seconds

---

## 🚀 Ready to Test!

You now have a complete testing guide.

**Start with:** Step-by-Step Setup Verification (above)

**Then:** Functional Testing (above)

**Finally:** Check off the Complete Verification Checklist

If everything checks off, your system is working correctly! 🎉

---

*For issues, check: README.md or QUICKSTART.md Troubleshooting*

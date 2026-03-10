import streamlit as st
import requests
from datetime import datetime

BACKEND_URL = "http://localhost:8000"

st.set_page_config(
    page_title="AI Document Chatbot",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    </style>
""", unsafe_allow_html=True)


def check_backend_health():
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        return response.status_code == 200
    except Exception:
        return False


def upload_document(uploaded_file):
    try:
        files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
        response = requests.post(f"{BACKEND_URL}/upload", files=files, timeout=30)
        
        if response.status_code == 200:
            return response.json()
        else:
            try:
                error_detail = response.json().get("detail", f"Upload failed with status {response.status_code}")
            except:
                error_detail = response.text if response.text else f"Upload failed with status {response.status_code}"
            return {"success": False, "error": error_detail}
    
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timeout. Backend server may be busy."}
    except Exception as e:
        return {"success": False, "error": f"Error: {str(e)}"}


def query_documents(query_text):
    try:
        payload = {"query": query_text}
        response = requests.post(f"{BACKEND_URL}/query", json=payload, timeout=120)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "error": response.json().get("detail", "Query failed"), "answer": None}
    
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timeout. LLM is taking too long to respond.", "answer": None}
    except Exception as e:
        return {"success": False, "error": f"Error: {str(e)}", "answer": None}


def list_documents():
    try:
        response = requests.get(f"{BACKEND_URL}/documents", timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return {"documents": [], "count": 0}
    except Exception:
        return {"documents": [], "count": 0}


def clear_documents():
    try:
        response = requests.delete(f"{BACKEND_URL}/documents", timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "message": "Failed to clear documents"}
    except Exception as e:
        return {"success": False, "message": f"Error: {str(e)}"}


def main():
    st.title("📄 AI Document Chatbot")
    st.subheader("Chat with your PDFs using AI-powered retrieval and generation")
    
    backend_healthy = check_backend_health()
    
    if not backend_healthy:
        st.error(
            """
            ❌ **Backend Server Not Running**
            
            Please start the backend server:
            ```
            uvicorn backend.main:app --reload
            ```
            """
        )
        return
    
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "📤 Upload Documents", "📋 Manage Documents"])
    
    with tab1:
        st.write("Ask questions about your uploaded documents")
        
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        
        st.write("---")
        st.write("**Chat History:**")
        
        if st.session_state.chat_history:
            for i, (query, answer) in enumerate(st.session_state.chat_history, 1):
                with st.container():
                    st.write(f"**Q{i}:** {query}")
                    
                    if answer["success"]:
                        st.write(f"**A{i}:**")
                        st.info(answer["answer"])
                    else:
                        st.error(f"Error: {answer['error']}")
                    
                    st.write("---")
        else:
            st.info("No chat history yet. Ask a question to start!")
        
        st.write("---")
        st.write("**Ask a Question:**")
        
        col1, col2 = st.columns([4, 1])
        
        with col1:
            user_query = st.text_area(
                "Enter your question",
                placeholder="What is this document about?",
                height=100,
                label_visibility="collapsed"
            )
        
        with col2:
            submit_button = st.button("Send", use_container_width=True)
        
        if submit_button and user_query:
            with st.spinner("Processing your question..."):
                result = query_documents(user_query)
            
            st.session_state.chat_history.append((user_query, result))
            
            if result["success"]:
                st.success("✅ Answer generated successfully")
                st.write("**Answer:**")
                st.info(result["answer"])
            else:
                st.error(f"❌ Error: {result['error']}")
        
        elif submit_button:
            st.warning("Please enter a question")
    
    with tab2:
        st.write("Upload PDF documents to the knowledge base")
        st.write("---")
        
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type="pdf",
            accept_multiple_files=True,
            help="Select one or more PDF files to upload"
        )
        
        if uploaded_files:
            st.write(f"**Files selected: {len(uploaded_files)}**")
            
            for file in uploaded_files:
                st.write(f"- {file.name} ({file.size / 1024:.2f} KB)")
            
            st.write("---")
            
            if st.button("📤 Upload and Process", use_container_width=True):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                successful_uploads = 0
                failed_uploads = 0
                
                for i, uploaded_file in enumerate(uploaded_files):
                    progress = (i) / len(uploaded_files)
                    progress_bar.progress(progress)
                    status_text.text(f"Processing {i+1} of {len(uploaded_files)}: {uploaded_file.name}")
                    
                    result = upload_document(uploaded_file)
                    
                    if result["success"]:
                        successful_uploads += 1
                        st.success(
                            f"✅ {uploaded_file.name}\n"
                            f"   - Chunks created: {result['chunks_created']}"
                        )
                    else:
                        failed_uploads += 1
                        st.error(f"❌ {uploaded_file.name}\n   Error: {result['error']}")
                
                progress_bar.progress(1.0)
                
                st.write("---")
                st.write("**Upload Summary:**")
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Successful", successful_uploads)
                with col2:
                    st.metric("Failed", failed_uploads)
                
                if failed_uploads == 0:
                    st.success("🎉 All documents processed successfully!")
                    st.info("You can now ask questions about these documents in the Chat tab.")
        else:
            st.info("No files selected. Click above to upload PDF files.")
    
    with tab3:
        st.write("View and manage your uploaded documents")
        st.write("---")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            if st.button("🔄 Refresh List", use_container_width=True):
                st.rerun()
        
        with col2:
            if st.button("🗑️ Clear All", use_container_width=True):
                st.warning("⚠️ This will delete all documents. Proceed?")
                if st.button("Yes, delete all documents", key="confirm_delete"):
                    result = clear_documents()
                    if result["success"]:
                        st.success("All documents cleared")
                        st.rerun()
                    else:
                        st.error(f"Error: {result['message']}")
        
        st.write("---")
        st.write("**Uploaded Documents:**")
        
        doc_list = list_documents()
        
        if doc_list["count"] > 0:
            st.metric("Total Documents", doc_list["count"])
            st.write("---")
            
            for i, doc in enumerate(doc_list["documents"], 1):
                st.write(f"{i}. {doc}")
        else:
            st.info("No documents uploaded yet. Use the 'Upload Documents' tab to add PDFs.")
        
        st.write("---")
        st.write("**System Information:**")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Backend URL:** {BACKEND_URL}")
            st.write(f"**Backend Status:** ✅ Running")
        
        with col2:
            st.write(f"**Session Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import shutil
import traceback

from rag_pipeline.document_loader import DocumentLoader
from rag_pipeline.embedder import EmbedderManager
from rag_pipeline.vector_store import VectorStore
from rag_pipeline.rag_engine import RAGEngine

# Load environment variables
load_dotenv()

app = FastAPI(title="Doc Assistant API")

# CORS - Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Models
class QueryRequest(BaseModel):
    question: str
    top_k: int = 3

class UploadResponse(BaseModel):
    filename: str
    status: str
    documents: int

# Initialize components (do this once)
print("Initializing RAG components...")
try:
    doc_loader = DocumentLoader()
    embedder = EmbedderManager()
    vector_store = VectorStore()
    rag_engine = RAGEngine(embedder, vector_store)
    print("✅ RAG components initialized successfully!")
except Exception as e:
    print(f"❌ Error initializing components: {e}")
    traceback.print_exc()

# Routes
@app.get("/")
async def root():
    return {
        "message": "Doc Assistant API running",
        "endpoints": {
            "upload": "POST /upload",
            "query": "POST /query",
            "health": "GET /health"
        }
    }

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a PDF document"""
    print(f"\n📥 Upload request received: {file.filename}")
    
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        # Create uploads directory
        os.makedirs("uploads", exist_ok=True)
        
        # Save file
        file_path = f"uploads/{file.filename}"
        print(f"💾 Saving file to: {file_path}")
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        print(f"✅ File saved successfully. Size: {len(content)} bytes")
        
        # Load and process
        print(f"📖 Loading PDF...")
        documents = doc_loader.load_pdf(file_path)
        print(f"✅ Loaded {len(documents)} pages")
        
        print(f"✂️ Chunking documents...")
        chunks = doc_loader.chunk_documents(documents)
        print(f"✅ Created {len(chunks)} chunks")
        
        # Embed
        print(f"🔢 Generating embeddings...")
        embeddings = embedder.embed_documents(
            [chunk.page_content for chunk in chunks]
        )
        print(f"✅ Generated {len(embeddings)} embeddings")
        
        # Store
        print(f"💾 Storing in vector DB...")
        vector_store.add_documents(chunks, embeddings)
        print(f"✅ Stored in vector database")
        
        response = UploadResponse(
            filename=file.filename,
            status="success",
            documents=len(chunks)
        )
        
        print(f"✅ Upload complete for {file.filename}")
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error uploading file: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.post("/query")
async def query_documents(request: QueryRequest):
    """Query the documents"""
    print(f"\n❓ Query received: {request.question}")
    
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        print(f"🔍 Searching vector DB...")
        result = rag_engine.query(request.question, request.top_k)
        print(f"✅ Query complete")
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error querying: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "message": "API is running"}

@app.options("/{full_path:path}")
async def preflight(full_path: str):
    """Handle preflight requests"""
    return {}

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*50)
    print("🚀 Starting Doc Assistant API")
    print("="*50)
    print("📍 Server: http://0.0.0.0:8000")
    print("📚 Docs: http://localhost:8000/docs")
    print("="*50 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
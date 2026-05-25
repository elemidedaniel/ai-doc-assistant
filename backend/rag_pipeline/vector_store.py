import chromadb
from chromadb.config import Settings
import os
from uuid import uuid4

class VectorStore:
    def __init__(self, persist_dir: str = "vector_db"):
        """Initialize Chroma vector store"""
        self.persist_dir = persist_dir
        os.makedirs(persist_dir, exist_ok=True)
        
        # Persistent Chroma client
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(self, documents, embeddings):
        """Add documents and embeddings to vector store"""
        ids = [str(uuid4()) for _ in documents]
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings.tolist(),
            documents=[doc.page_content for doc in documents],
            metadatas=[doc.metadata for doc in documents]
        )
        
        return ids
    
    def search(self, query_embedding, top_k: int = 3):
        """Search for similar documents"""
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )
        
        return {
            "documents": results["documents"][0],
            "distances": results["distances"][0],
            "metadatas": results["metadatas"][0],
            "ids": results["ids"][0]
        }
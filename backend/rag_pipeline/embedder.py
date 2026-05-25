from sentence_transformers import SentenceTransformer
import numpy as np

class EmbedderManager:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize embedding model (open source, free)"""
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = 384
    
    def embed_documents(self, texts: list) -> list:
        """Convert texts to embeddings"""
        return self.model.encode(texts, show_progress_bar=True)
    
    def embed_query(self, query: str) -> np.ndarray:
        """Convert single query to embedding"""
        return self.model.encode(query)
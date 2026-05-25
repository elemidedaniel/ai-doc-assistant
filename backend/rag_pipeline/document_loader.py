from typing import List
from langchain_community.document_loaders import PyPDFLoader
from langchain.schema import Document
import os

class DocumentLoader:
    def __init__(self):
        self.upload_dir = "uploads"
        os.makedirs(self.upload_dir, exist_ok=True)
    
    def load_pdf(self, file_path: str) -> List[Document]:
        """Load PDF and return as documents"""
        print(f"   📄 Opening PDF: {file_path}")
        loader = PyPDFLoader(file_path)
        pages = loader.load()
        print(f"   ✅ Loaded {len(pages)} pages from PDF")
        
        # Add metadata
        for doc in pages:
            doc.metadata["source"] = os.path.basename(file_path)
        
        return pages
    
    def chunk_documents(self, documents: List[Document], 
                       chunk_size: int = 1000, 
                       chunk_overlap: int = 200) -> List[Document]:
        """Split documents into chunks"""
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        
        print(f"   ✂️ Chunking {len(documents)} documents...")
        
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )
        
        chunks = splitter.split_documents(documents)
        print(f"   ✅ Created {len(chunks)} chunks")
        
        return chunks
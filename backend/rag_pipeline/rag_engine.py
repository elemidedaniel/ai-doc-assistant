from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, SystemMessage
import os

class RAGEngine:
    def __init__(self, embedder, vector_store):
        """Initialize RAG engine with LLM"""
        self.embedder = embedder
        self.vector_store = vector_store
        
        groq_api_key = os.getenv("GROQ_API_KEY")
        
        if not groq_api_key:
            raise ValueError("GROQ_API_KEY not set in .env file")
        
        print(f"   🤖 Initializing Groq LLM...")
        
        # Use mixtral or gemma (most stable options)
        self.llm = ChatGroq(
            groq_api_key=groq_api_key,
            model_name="llama-3.3-70b-versatile",   # Stable model
            temperature=0.5,
            max_tokens=1024
        )
        print(f"   ✅ LLM initialized with model: llama-3.3-70b-versatile")
        
        # Common greetings and conversational phrases
        self.greetings = {
            'hello': 'Hi there! 👋 I\'m Doc Assistant, your AI document guide. How can I help you with your documents today?',
            'hi': 'Hello! 👋 I\'m here to help you find information in your documents. What would you like to know?',
            'hey': 'Hey! 👋 Ready to explore your documents? Ask me anything!',
            'thanks': 'You\'re welcome! Happy to help. 😊',
            'thank you': 'You\'re welcome! Glad I could assist. 😊',
            'goodbye': 'Goodbye! Feel free to come back anytime. 👋',
            'bye': 'See you later! 👋',
            'how are you': 'I\'m doing great, thanks for asking! 😊 How can I help you with your documents?',
            'what can you do': 'I can help you find information in your uploaded documents! Try asking me questions about the content, and I\'ll search through them to find answers. I can:\n• Answer specific questions about document content\n• Summarize key information\n• Find relevant sections\n\nWhat would you like to know?'
        }
    
    def _is_greeting(self, question: str) -> str:
        """Check if question is a greeting and return response if so"""
        question_lower = question.lower().strip().rstrip('?!.')
        
        # Check for exact or close matches
        for greeting, response in self.greetings.items():
            if greeting == question_lower or question_lower.startswith(greeting):
                return response
        
        return None
    
    def query(self, question: str, top_k: int = 5):
        """Answer question based on documents with improved context awareness"""
        
        print(f"   🔍 Querying documents...")
        
        # Check if it's a greeting first
        greeting_response = self._is_greeting(question)
        if greeting_response:
            return {
                "answer": greeting_response,
                "sources": [],
                "confidence": 1.0
            }
        
        # Step 1: Embed the question
        query_embedding = self.embedder.embed_query(question)
        print(f"   ✅ Question embedded ({len(query_embedding)} dimensions)")
        
        # Step 2: Search for relevant documents
        search_results = self.vector_store.search(query_embedding, top_k)
        print(f"   ✅ Found {len(search_results['documents'])} relevant chunks")
        
        # Step 3: Build context
        context = "\n\n".join(search_results["documents"])
        sources = search_results["metadatas"]
        distances = search_results["distances"]
        
        # If no relevant context found, ask user to upload documents
        if not context.strip() or (len(distances) > 0 and min(distances) > 0.7):
            return {
                "answer": "I don't have any uploaded documents to search yet. Please upload a PDF document first using the upload button on the left. Once you've uploaded a document, I'll be able to answer questions about its content! 📄",
                "sources": [],
                "confidence": 0.0
            }
        
        # Step 4: Generate answer using improved LLM prompt
        system_prompt = """You are Doc Assistant, a professional and helpful AI assistant specialized in answering questions about documents.

Your responsibilities:
1. Answer questions based ONLY on the provided document context
2. Be concise, clear, and professional
3. If the exact answer isn't in the documents, acknowledge that and provide your best interpretation
4. Always maintain a conversational and friendly tone
5. Provide accurate information without making up details

Guidelines:
- Keep responses 2-4 sentences unless more detail is needed
- Use the exact terminology from the documents when possible
- If you're uncertain, admit it
- Suggest the user ask a more specific question if needed"""
        
        user_prompt = f"""User's Question: {question}

Document Context:
{context}

Please provide a helpful, accurate answer based on the document context above."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        print(f"   🤖 Generating answer with LLM...")
        response = self.llm.invoke(messages)
        print(f"   ✅ Answer generated")
        
        # Calculate confidence (1 - average distance = similarity)
        # Distances are 0-1 where 0 = perfect match, 1 = no match
        avg_distance = sum(distances) / len(distances) if distances else 0.5
        confidence = max(0, 1 - avg_distance)
        
        return {
            "answer": response.content,
            "sources": sources,
            "confidence": float(confidence)
        }
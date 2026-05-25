# AI Document Assistant

An AI-powered document assistant built with React, FastAPI, LangChain, ChromaDB, and Groq.  
This application allows users to upload PDF documents and ask contextual questions using Retrieval-Augmented Generation (RAG).

---

## Features

- Upload and process PDF documents
- Semantic search with vector embeddings
- AI-powered question answering
- Context-aware responses using RAG
- Fast and lightweight React frontend
- FastAPI backend API
- ChromaDB vector storage
- Groq LLM integration
- Clean chat interface
- Source citation support

---

## Tech Stack

### Frontend
- React
- Tailwind CSS
- JavaScript
- Axios

### Backend
- FastAPI
- Python
- LangChain
- ChromaDB
- Sentence Transformers
- Groq API

### AI / RAG
- Embeddings
- Vector Search
- Context Retrieval
- Large Language Models (LLMs)

---

## Project Structure

```bash
ai-doc-assistant/
│
├── backend/
│   ├── src/
│   ├── data/
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── screenshots/
├── README.md
└── .gitignore


Example Workflow
    Upload a PDF document
    System extracts and chunks text
    mbeddings are generated
    Chunks stored in ChromaDB
    User asks questions
    Relevant context retrieved
    LLM generates contextual response


    ## Future Improvements
Streaming AI responses
Authentication
Multi-document support
Conversation memory
Markdown rendering
Dark mode
File management dashboard
Hybrid search
AI-generated summaries
Citation highlighting
Learning Outcomes

This project demonstrates practical understanding of:

Retrieval-Augmented Generation (RAG)
Embeddings and semantic search
Vector databases
LLM integration
Fullstack AI application development
API communication
Frontend/backend architecture
Author
Elemide Daniel Korede

Frontend Developer & AI Product Builder

Portfolio:
https://daniel-elemide.vercel.app/

GitHub:
https://github.com/elemidedaniel


## Screenshots

### AI Assistant Interface

![AI Assistant](./screenshots/ai-assistant.JPEG)
# Autonomous Technology Searching Agent with CI/CD Integration

## Project Overview

This project presents an **integrated intelligent system** that combines **Agentic AI**, **Retrieval-Augmented Generation (RAG)**, and **CI/CD-enabled frontend deployment**.

The system is capable of:

*  Understanding and answering questions from uploaded documents (RAG)
*  Performing autonomous research using an AI agent
*  Providing a user interface via a Vue.js frontend
*  Supporting CI/CD pipeline integration for deployment


## System Architecture


Frontend (Vue.js)
        ↓
FastAPI Backend
        ↓
Decision Layer (Agent)
        ↓
 ┌───────────────┐
 │               │
RAG (FAISS)   Agent (Research)
 │               │
 └───────┬───────┘
         ↓
     Response to User


## Key Features

### Agentic AI

* Autonomous decision-making based on user queries
* Handles general and research-based questions

### RAG (Retrieval-Augmented Generation)

* Accepts PDF uploads
* Splits text into chunks
* Generates embeddings using HuggingFace
* Stores vectors using FAISS
* Retrieves relevant context for accurate answers

### FastAPI Backend

* Unified API for Agent + RAG
* Endpoints:

  * `/upload/` → Upload PDF
  * `/query` → Ask questions

### Vue.js Frontend

* Interactive UI for user queries
* Connected to backend APIs

### CI/CD Integration

* Automated build and deployment pipeline
* Supports scalable deployment (AWS-ready)

## Tech Stack

* **Backend:** Python, FastAPI
* **AI/ML:** LangChain, FAISS, HuggingFace Embeddings
* **Frontend:** Vue.js
* **DevOps:** AWS, CI/CD Pipelines
* **Other Tools:** Git, GitHub

## Installation & Setup

### 1. Clone Repository

```bash
git clone hhttps://github.com/Prateeksha-Shukla/Autonomous-Tech-Agent.git
cd Autonomous-Tech-Agent
```

### 2. Setup Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

### 3. Setup Frontend

```bash
cd vue-cicd-app/vue-cicd-app
npm install
npm run serve
```

## Usage

### Upload Document

* Go to: `http://127.0.0.1:8000/docs`
* Use `/upload/` endpoint to upload a PDF


### Ask Questions

#### RAG-based Query (Document-based)

```json
{
  "user_input": "Explain system architecture"
}
```

#### Agent-based Query (General knowledge)

```json
{
  "user_input": "Latest AI trends in 2025"
}
```

## How It Works

1. User sends a query
2. Agent analyzes the query
3. System decides:

   * Use **RAG** → if document-related
   * Use **Agent** → if general query
4. Response is returned to user

---

## Key Highlights

*  Integrated multiple AI systems into one pipeline
*  Dynamic decision-making between Agent and RAG
*  Modular and scalable architecture
*  Real-time document-based question answering
* CI/CD ready deployment


## Demo Flow (For Presentation)

1. Start backend and frontend
2. Upload a PDF
3. Ask document-based query → shows RAG
4. Ask general query → shows Agent
5. Explain integration and decision logic


## Future Enhancements

* ChatGPT-style response generation (LLM integration)
* Persistent vector database (Chroma / Pinecone)
* Authentication system
* Kubernetes deployment
* Real-time streaming responses


## Conclusion

This project demonstrates how **Agentic AI, RAG, and DevOps practices** can be combined into a **single intelligent, scalable system**, making it suitable for real-world AI applications.



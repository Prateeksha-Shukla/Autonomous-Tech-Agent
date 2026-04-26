from fastapi import FastAPI, UploadFile, File
import sys
import os
import shutil

# Fix path FIRST
sys.path.append(os.path.abspath(".."))

# Agent import
from Autonomous_Tech_Research_Agent.agents import run_agent

# RAG imports
from rag_project.pdf_loader import load_pdf
from rag_project.text_splitter import split_text
from rag_project.rag_pipeline import create_vector_store, retrieve_docs

app = FastAPI()

# Global vector DB
db = None


# HOME API
@app.get("/")
def home():
    return {"message": "Backend is running"}


# UPLOAD API
@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    global db

    try:
        # Create folder if not exists
        os.makedirs("rag_project/data", exist_ok=True)

        file_path = f"rag_project/data/{file.filename}"

        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        print("PDF saved at:", file_path)

        # Process PDF
        docs = load_pdf(file_path)
        chunks = split_text(docs)

        db = create_vector_store(chunks)

        if db is None:
            return {"message": "Failed to process document"}

        return {"message": "File uploaded and processed successfully"}

    except Exception as e:
        print("Upload Error:", e)
        return {"error": "Upload failed"}


# RAG FUNCTION (IMPROVED)
def query_rag(user_query):
    global db

    if db is None:
        return "No document uploaded yet."

    docs = retrieve_docs(db, user_query)

    if not docs:
        return "No relevant information found."

    # Combine multiple chunks (better answer)
    return "\n\n".join([doc.page_content for doc in docs])


# MAIN QUERY API (AGENT + RAG)
@app.post("/query")
def query(data: dict):
    user_input = data.get("user_input")

    if not user_input:
        return {"response": "Please provide a valid query."}

    # Step 1: Agent runs
    decision = run_agent(user_input)
    print("Agent decision:", decision)

    # Step 2: Smart routing
    if any(keyword in user_input.lower() for keyword in [
        "explain", "what", "define", "describe", "architecture", "components"
    ]):
        result = query_rag(user_input)
    else:
        result = decision

    return {"response": result}
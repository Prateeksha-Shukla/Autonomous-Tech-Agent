from fastapi import FastAPI, UploadFile, File
import shutil
import os

# FIXED IMPORTS (VERY IMPORTANT)
from rag_project.pdf_loader import load_pdf
from rag_project.text_splitter import split_text
from rag_project.rag_pipeline import create_vector_store, retrieve_docs

app = FastAPI()

# Global DB
db = None


@app.get("/")
def home():
    return {"message": "RAG API is running"}


@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    # Ensure data folder exists
    os.makedirs("rag_project/data", exist_ok=True)

    file_path = f"rag_project/data/{file.filename}"

    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Process PDF
    docs = load_pdf(file_path)
    chunks = split_text(docs)

    global db
    db = create_vector_store(chunks)

    return {"message": "File uploaded and processed successfully"}


@app.get("/ask/")
def ask(query: str):
    global db

    if db is None:
        return {"error": "Please upload a PDF first"}

    docs = retrieve_docs(db, query)

    if not docs:
        return {"answer": "No relevant information found"}

    return {"answer": docs[0].page_content}


# MAIN FUNCTION FOR BACKEND INTEGRATION
def query_rag(user_query):
    global db

    if db is None:
        return "No document uploaded yet."

    docs = retrieve_docs(db, user_query)

    if not docs:
        return "No relevant information found."

    return docs[0].page_content
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

# Load embedding model once
embedding_model = HuggingFaceEmbeddings()

# Create vector store
def create_vector_store(chunks):
    try:
        texts = [doc.page_content for doc in chunks if doc.page_content.strip() != ""]

        if not texts:
            print("No valid text found in PDF")
            return None

        db = FAISS.from_texts(texts, embedding_model)

        print("Vector store created successfully")

        return db

    except Exception as e:
        print("Error creating vector store:", e)
        return None


# Retrieve documents
def retrieve_docs(db, query):
    try:
        if db is None:
            return []

        docs = db.similarity_search(query, k=3)

        return docs

    except Exception as e:
        print("Error retrieving documents:", e)
        return []
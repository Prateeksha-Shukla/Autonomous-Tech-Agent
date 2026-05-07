from langchain_community.vectorstores import FAISS

from langchain_huggingface import (
    HuggingFaceEmbeddings
)

# ================= EMBEDDING MODEL =================
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# ================= CREATE VECTOR STORE =================
def create_vector_store(chunks):

    try:

        if not chunks:

            print("No chunks found")

            return None

        print(f"Creating DB with {len(chunks)} chunks")

        db = FAISS.from_documents(
            chunks,
            embedding_model
        )

        print("Vector DB created successfully")

        return db

    except Exception as e:

        print(
            "Vector Store Error:",
            e
        )

        return None


# ================= RETRIEVE DOCS =================
def retrieve_docs(db, query):

    try:

        print("\n========== QUERY ==========")
        print(query)

        if db is None:

            print("DB IS NONE")

            return []

        docs = db.similarity_search(
            query,
            k=10
        )

        print(
            f"\nRetrieved {len(docs)} docs"
        )

        print("\n========== RETRIEVED DOCS ==========\n")

        for i, doc in enumerate(docs):

            print(f"\nDOC {i+1}:\n")

            print(doc.page_content[:500])

            print("\n=====================\n")

        return docs

    except Exception as e:

        print(
            "Retrieve Error:",
            e
        )

        return []
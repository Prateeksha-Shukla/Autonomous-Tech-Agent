from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

import sys
import os
import shutil
import re

# ================= FIX PROJECT PATH =================
sys.path.append(os.path.abspath(".."))

# ================= IMPORTS =================
from Autonomous_Tech_Research_Agent.agents import run_agent

from rag_project.pdf_loader import load_pdf
from rag_project.text_splitter import split_text

from rag_project.rag_pipeline import (
    create_vector_store,
    retrieve_docs
)

# ================= FASTAPI APP =================
app = FastAPI()

# ================= CORS =================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= GLOBAL VECTOR DATABASE =================
db = None


# ================= BASE DIRECTORY =================
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

# ================= DATA FOLDER =================
DATA_FOLDER = os.path.join(
    BASE_DIR,
    "rag_project",
    "data"
)

os.makedirs(
    DATA_FOLDER,
    exist_ok=True
)


# ================= CLEAN RESPONSE =================
def clean_response(text):

    # Remove emojis
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "]+",
        flags=re.UNICODE,
    )

    text = emoji_pattern.sub(
        r"",
        text
    )

    # Remove unwanted labels
    remove_words = [

        "Query:",
        "Answer:",
        "Explanation:",
        "Summary:",
        "✨",
        "🔥",
        "**",
        "###",
        "##",

    ]

    for word in remove_words:

        text = text.replace(
            word,
            ""
        )

    # Remove extra new lines
    text = re.sub(
        r"\n+",
        "\n",
        text
    )

    return text.strip()


# ================= PDF UPLOAD API =================
@app.post("/upload/")
async def upload_file(
    file: UploadFile = File(...)
):

    global db

    try:

        # Save PDF
        file_path = os.path.join(
            DATA_FOLDER,
            file.filename
        )

        with open(
            file_path,
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        print(
            "PDF SAVED:",
            file_path
        )

        # Load PDF
        docs = load_pdf(file_path)

        # Split text
        chunks = split_text(docs)

        # Create vector DB
        db = create_vector_store(chunks)

        print(
            "PDF processed successfully"
        )

        return {

            "message":
            "PDF uploaded successfully"

        }

    except Exception as e:

        print(
            "Upload Error:",
            e
        )

        return {

            "error":
            "PDF upload failed"

        }


# ================= QUERY =================
@app.post("/query")
def query(data: dict):

    global db

    try:

        user_input = data.get(
            "user_input"
        )

        print("BACKEND HIT:", user_input)

        # Empty input
        if not user_input:

            return {
                "response":
                "Please enter a valid query."
            }

        # ================= PDF RAG MODE =================
        if db is not None:

            try:

                docs = retrieve_docs(
                    db,
                    user_input
                )

                print("Retrieved Docs:", len(docs))

                # ================= FIND BEST CHUNK =================
                best_doc = None

                for doc in docs:

                    content = (
                        doc.page_content.lower()
                    )

                    # Skip TOC pages
                    if "table of contents" in content:
                        continue

                    # Skip reference pages
                    if "references" in content:
                        continue

                    # FIRST VALID CHUNK
                    best_doc = doc
                    break

                # No valid chunk
                if best_doc is None:

                    return {

                        "response":
                        "No relevant information found in uploaded PDF."

                    }

                print("RAG USED")

                # ================= GET TEXT =================
                context = (
                    best_doc.page_content
                )

                # Clean text
                cleaned_context = (
                    clean_response(
                        context
                    )
                )

                # Limit output
                cleaned_context = (
                    cleaned_context[:500]
                )

                final_response = f"""
Answer from uploaded PDF:

{cleaned_context}
"""

                return {

                    "response":
                    final_response.strip()

                }

            except Exception as e:

                print("RAG Error:", e)

                return {

                    "response":
                    "Error while retrieving PDF answer."

                }

        # ================= AI AGENT MODE =================
        print("AGENT USED")

        result = run_agent(
            user_input
        )

        cleaned_result = (
            clean_response(
                result
            )
        )

        return {

            "response":
            cleaned_result

        }

    except Exception as e:

        print("Query Error:", e)

        return {

            "response":
            "Something went wrong."

        }

                # ================= FILTER DOCS =================
filtered_docs = []

for doc in docs:

    content = (
        doc.page_content.lower()
    )

    # Skip only pure TOC pages
    if (
        "table of contents" in content
        and "2.1 application design" in content
        and "2.2 process flow" in content
        and "2.3 information flow" in content
    ):
        continue

    filtered_docs.append(doc)

docs = filtered_docs
                # ================= DOC FOUND =================
                if docs and len(docs) > 0:

                    print("RAG USED")

                    best_doc = None

                    query_lower = (
                        user_input.lower()
                    )

                    # ================= PRIORITY MATCHING =================
                    for doc in docs:

                        content = (
                            doc.page_content.lower()
                        )

                        if (
                            "application design" in query_lower
                            and "application design" in content
                        ):

                            best_doc = doc
                            break

                        elif (
                            "system architecture" in query_lower
                            and "system architecture" in content
                        ):

                            best_doc = doc
                            break

                        elif (
                            "information flow" in query_lower
                            and "information flow" in content
                        ):

                            best_doc = doc
                            break

                        elif (
                            "system overview" in query_lower
                            and "system overview" in content
                        ):

                            best_doc = doc
                            break

                    # ================= FALLBACK =================
                    if best_doc is None:

                        best_doc = docs[0]

                    # ================= FINAL CONTEXT =================
                    context = (
                        best_doc.page_content
                    )

                    cleaned_context = (
                        clean_response(
                            context
                        )
                    )

                    # Limit output
                    cleaned_context = (
                        cleaned_context[:400]
                    )

                    final_response = f"""
Answer from uploaded PDF:

{cleaned_context}
"""

                    return {

                        "response":
                        final_response.strip()

                    }

                # ================= NO DOC FOUND =================
                else:

                    return {

                        "response":
                        "No relevant information found in uploaded PDF."

                    }

            except Exception as e:

                print(
                    "RAG Error:",
                    e
                )

                return {

                    "response":
                    "Error while searching uploaded PDF."

                }

        # ================= AGENT MODE =================
        print("AGENT USED")

        result = run_agent(
            user_input
        )

        cleaned_result = (
            clean_response(
                result
            )
        )

        return {

            "response":
            cleaned_result

        }

    except Exception as e:

        print(
            "Query Error:",
            e
        )

        return {

            "response":
            "Something went wrong."

        }


# ================= FRONTEND PATH =================
frontend_path = os.path.abspath(

    os.path.join(

        os.path.dirname(__file__),

        "..",

        "vue-cicd-app",

        "vue-cicd-app",

        "dist"

    )

)

print(
    "Frontend path:",
    frontend_path
)

print(
    "Frontend exists:",
    os.path.exists(frontend_path)
)

# ================= SERVE FRONTEND =================
app.mount(

    "/",

    StaticFiles(

        directory=frontend_path,

        html=True

    ),

    name="frontend"

)
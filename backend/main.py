from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

import sys
import os
import shutil
import re

# ================= FIX PATH =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
sys.path.append(PROJECT_ROOT)

# ================= IMPORTS =================
from Autonomous_Tech_Research_Agent.agents import run_agent

from rag_project.pdf_loader import load_pdf
from rag_project.text_splitter import split_text

from rag_project.rag_pipeline import (
    create_vector_store,
    retrieve_docs,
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

# ================= GLOBAL VECTOR DB =================
db = None


# ================= CLEAN RESPONSE =================
def clean_response(text):
    if not text:
        return ""

    text = str(text)

    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "]+",
        flags=re.UNICODE,
    )

    text = emoji_pattern.sub("", text)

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
        text = text.replace(word, "")

    text = re.sub(r"\n+", "\n", text)

    return text.strip()


# ================= EXTRACT RELEVANT SECTION =================
def extract_relevant_section(text, user_input):
    text = clean_response(text)

    if not text:
        return ""

    question = user_input.lower()

    section_keywords = {
        "information flow": [
            "information flow",
            "data flow",
        ],
        "system architecture": [
            "system architecture",
            "architecture diagram",
        ],
        "process flow": [
            "process flow",
            "process flow description",
        ],
        "system overview": [
            "system overview",
        ],
        "application design": [
            "application design",
            "app design",
            "application UI",
            "user interface design",
            "frontend design",
        ],
        "introduction": [
            "introduction",
        ],
        "methodology": [
            "methodology",
            "method",
            "approach",
        ],
        "conclusion": [
            "conclusion",
            "future scope",
            "result",
        ],
    }

    matched_topic = None

    for topic, keywords in section_keywords.items():
        for keyword in keywords:
            if keyword in question:
                matched_topic = topic
                break

        if matched_topic:
            break

    # Important: do not return random PDF text for unknown topics
    if not matched_topic:
        return ""

    lines = text.splitlines()
    relevant_lines = []
    collecting = False

    for line in lines:
        clean_line = line.strip()
        lower_line = clean_line.lower()

        if not clean_line:
            continue

        if matched_topic in lower_line:
            collecting = True

        elif collecting and re.match(r"^\d+(\.\d+)*\s+", clean_line):
            break

        elif collecting and "medicaps university" in lower_line:
            break

        elif collecting and "project report" in lower_line:
            break

        if collecting:
            relevant_lines.append(clean_line)

    extracted = "\n".join(relevant_lines).strip()

    if extracted:
        return extracted[:500]

    return ""


# ================= PDF UPLOAD =================
@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    global db

    try:
        os.makedirs("rag_project/data", exist_ok=True)

        safe_filename = os.path.basename(file.filename)
        file_path = f"rag_project/data/{safe_filename}"

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        docs = load_pdf(file_path)

        if not docs:
            return {
                "error": "PDF uploaded, but no text could be extracted from it."
            }

        print("PDF pages loaded:", len(docs))
        print("First page preview:", docs[0].page_content[:300])

        chunks = split_text(docs)

        if not chunks:
            return {
                "error": "PDF uploaded, but no text chunks were created."
            }

        print("PDF chunks created:", len(chunks))

        db = create_vector_store(chunks)

        print("PDF uploaded & vector DB created")

        return {
            "message": "PDF uploaded successfully"
        }

    except Exception as e:
        print("Upload Error:", e)

        return {
            "error": "PDF upload failed"
        }


# ================= QUERY =================
@app.post("/query")
def query(data: dict):
    global db

    try:
        user_input = data.get("user_input")

        print("BACKEND HIT:", user_input)

        if not user_input:
            return {
                "response": "Please enter a valid query."
            }

        # ================= PDF RAG MODE =================
        if db is not None:
            try:
                docs = retrieve_docs(db, user_input) or []

                print("Retrieved Docs:", len(docs))

                filtered_docs = []

                for doc in docs:
                    content = doc.page_content.lower()

                    if (
                        "table of contents" in content
                        or content.strip() == "references"
                    ):
                        continue

                    filtered_docs.append(doc)

                if filtered_docs:
                    docs = filtered_docs

                if docs and len(docs) > 0:
                    print("RAG USED")

                    context = ""

                    for doc in docs:
                        extracted = extract_relevant_section(
                            doc.page_content,
                            user_input,
                        )

                        if extracted:
                            context = extracted
                            break

                    if context:
                        context = context[:800]

                        final_response = f"""
Answer from uploaded PDF:

{context}
"""

                        return {
                            "response": final_response.strip()
                        }

                # ================= RAG FAILED, USE AGENT =================
                print("RAG found no useful answer. Falling back to agent.")

                agent_answer = get_agent_response(user_input)

                return {
                    "response": f"I could not find a clear answer in the uploaded PDF, so I searched using the AI agent:\n\n{agent_answer}"
                }

            except Exception as e:
                print("RAG Error:", e)

                agent_answer = get_agent_response(user_input)

                return {
                    "response": f"There was an issue reading the uploaded PDF, so I searched using the AI agent:\n\n{agent_answer}"
                }

        # ================= AI AGENT MODE =================
        agent_answer = get_agent_response(user_input)

        return {
            "response": agent_answer
        }

    except Exception as e:
        print("Query Error:", e)

        return {
            "response": "Something went wrong."
        }


# ================= FRONTEND =================
frontend_path = os.path.abspath(
    os.path.join(
        BASE_DIR,
        "..",
        "vue-cicd-app",
        "vue-cicd-app",
        "dist",
    )
)

print("Frontend path:", frontend_path)

# ================= SERVE FRONTEND =================
app.mount(
    "/",
    StaticFiles(
        directory=frontend_path,
        html=True,
    ),
    name="frontend",
)

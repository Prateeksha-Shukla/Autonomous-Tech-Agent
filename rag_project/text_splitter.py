from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_text(documents):
    try:
        if not documents:
            print("No documents to split")
            return []

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

        chunks = splitter.split_documents(documents)

        print(f"Created {len(chunks)} text chunks")

        return chunks

    except Exception as e:
        print("Error splitting text:", e)
        return []
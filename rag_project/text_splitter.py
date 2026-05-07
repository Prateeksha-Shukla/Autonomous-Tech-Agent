from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

def split_text(documents):

    try:

        if not documents:

            print("No documents found")
            return []

        splitter = (
            RecursiveCharacterTextSplitter(

                chunk_size=800,

                chunk_overlap=150,

                separators=[
                    "\n\n",
                    "\n",
                    ". ",
                    " "
                ]

            )
        )

        chunks = splitter.split_documents(
            documents
        )

        print(
            f"Created {len(chunks)} chunks"
        )

        return chunks

    except Exception as e:

        print(
            "Text Split Error:",
            e
        )

        return []
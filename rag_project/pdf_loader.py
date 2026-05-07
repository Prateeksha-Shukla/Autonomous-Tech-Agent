from langchain_community.document_loaders import (
    PyPDFLoader
)


def load_pdf(file_path):

    try:

        loader = PyPDFLoader(file_path)

        documents = loader.load()

        print(
            f"Loaded {len(documents)} pages"
        )

        # DEBUG PRINT
        for i, doc in enumerate(documents[:2]):

            print(
                f"\nPAGE {i + 1}:\n"
            )

            print(
                doc.page_content[:500]
            )

        return documents

    except Exception as e:

        print(
            "PDF Load Error:",
            e
        )

        return []
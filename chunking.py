from langchain_text_splitters import RecursiveCharacterTextSplitter

def create_chunks(pages):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = []

    for page in pages:
        text_chunks = text_splitter.split_text(page["text"])

        for chunk in text_chunks:
            chunks.append({
                "text": chunk,
                "page": page["page"]
            })

    return chunks
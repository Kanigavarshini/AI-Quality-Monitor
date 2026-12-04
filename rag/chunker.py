def chunk_text(text, chunk_size=100, overlap=20):
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        chunks.append(" ".join(words[start:start + chunk_size]))
        if start + chunk_size >= len(words):
            break
        start += chunk_size - overlap

    return chunks


def create_chunks(documents):
    chunks = []
    for document in documents:
        for chunk in chunk_text(document["text"]):
            chunks.append({"filename": document["filename"], "text": chunk})
    return chunks